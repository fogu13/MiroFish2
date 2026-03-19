"""
Feedback Ingestion Service
Handles importing real-world campaign feedback from various sources (CSV, manual entry).
"""

import csv
import uuid
import io
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple

from ..models.feedback import FeedbackEntry, FeedbackSource, FeedbackManager
from ..utils.logger import get_logger

logger = get_logger('mirofish.feedback_ingestion')

# Maximum rows to process from a single CSV upload
MAX_CSV_ROWS = 10000

# Valid dimensions for feedback entries
VALID_DIMENSIONS = {
    "sentiment", "engagement", "conversion",
    "awareness", "brand_perception", "purchase_intent"
}

# Valid directions for feedback entries
VALID_DIRECTIONS = {"positive", "negative", "neutral", "mixed"}

# Column name mappings: common CSV header variations -> standard field names
COLUMN_MAPPINGS = {
    # segment mappings
    "segment": "segment",
    "consumer_segment": "segment",
    "consumer segment": "segment",
    "audience": "segment",
    "audience_segment": "segment",
    "audience segment": "segment",
    "target_segment": "segment",
    "target segment": "segment",
    "group": "segment",
    "customer_segment": "segment",
    "customer segment": "segment",
    # dimension mappings
    "dimension": "dimension",
    "aspect": "dimension",
    "category": "dimension",
    "type": "dimension",
    "metric_type": "dimension",
    "metric type": "dimension",
    # metric_name mappings
    "metric_name": "metric_name",
    "metric name": "metric_name",
    "metric": "metric_name",
    "kpi": "metric_name",
    "measure": "metric_name",
    "indicator": "metric_name",
    # value mappings
    "value": "value",
    "score": "value",
    "rating": "value",
    "result": "value",
    "actual_value": "value",
    "actual value": "value",
    "nps": "value",
    "percentage": "value",
    # direction mappings
    "direction": "direction",
    "sentiment": "direction",
    "trend": "direction",
    "actual_direction": "direction",
    "actual direction": "direction",
    # description mappings
    "description": "description",
    "notes": "description",
    "comment": "description",
    "comments": "description",
    "feedback": "description",
    "summary": "description",
    # raw_text mappings
    "raw_text": "raw_text",
    "raw text": "raw_text",
    "text": "raw_text",
    "verbatim": "raw_text",
    "response": "raw_text",
    "open_ended": "raw_text",
    "open ended": "raw_text",
}

# Positive and negative sentiment keywords for direction detection
POSITIVE_KEYWORDS = {
    "positive", "good", "great", "excellent", "love", "amazing",
    "fantastic", "wonderful", "happy", "satisfied", "improved",
    "increase", "growth", "strong", "favorable", "high"
}

NEGATIVE_KEYWORDS = {
    "negative", "bad", "poor", "terrible", "hate", "awful",
    "disappointed", "unhappy", "dissatisfied", "declined",
    "decrease", "drop", "weak", "unfavorable", "low"
}


    # Characters that can trigger formula injection in spreadsheet software
CSV_INJECTION_CHARS = {'=', '+', '-', '@', '\t', '\r', '\n'}


def _sanitize_csv_value(value: str) -> str:
    """
    Sanitize a CSV cell value to prevent formula injection.
    Prefixes dangerous leading characters with a single quote.

    Args:
        value: Raw cell value

    Returns:
        Sanitized value
    """
    if value and value[0] in CSV_INJECTION_CHARS:
        return "'" + value
    return value


class FeedbackIngestionService:
    """
    Feedback Ingestion Service
    Handles importing real-world campaign feedback from various sources.
    """

    def __init__(self):
        self.logger = logger

    def ingest_csv(
        self,
        simulation_id: str,
        csv_content: str,
        source_name: str = ""
    ) -> List[FeedbackEntry]:
        """
        Parse CSV content and create feedback entries.

        Args:
            simulation_id: Simulation ID to associate feedback with
            csv_content: Raw CSV string content
            source_name: Optional name for the CSV source

        Returns:
            List of created FeedbackEntry objects
        """
        self.logger.info(
            "Starting CSV ingestion for simulation %s (source: %s)",
            simulation_id, source_name or "unnamed"
        )

        entries = []

        try:
            reader = csv.DictReader(io.StringIO(csv_content))

            if reader.fieldnames is None:
                self.logger.warning("CSV has no headers, returning empty list")
                return []

            # Build column mapping from actual headers
            column_map = {}
            for header in reader.fieldnames:
                mapped = self._map_column_name(header)
                if mapped:
                    column_map[header] = mapped

            self.logger.info(
                "Detected column mappings: %s",
                {k: v for k, v in column_map.items()}
            )

            # Check that we have at least one required field
            mapped_fields = set(column_map.values())
            required_any = {"segment", "metric_name", "description"}
            if not mapped_fields.intersection(required_any):
                self.logger.warning(
                    "CSV missing required columns. Need at least one of: %s. Found mappings: %s",
                    required_any, mapped_fields
                )
                return []

            row_count = 0
            for row in reader:
                row_count += 1

                if row_count > MAX_CSV_ROWS:
                    self.logger.warning(
                        "CSV row limit reached (%d rows). Stopping ingestion.",
                        MAX_CSV_ROWS
                    )
                    break

                # Extract mapped values from the row, sanitizing to prevent CSV injection
                mapped_row = {}
                for original_header, standard_field in column_map.items():
                    value = row.get(original_header, "").strip()
                    if value:
                        mapped_row[standard_field] = _sanitize_csv_value(value)

                # Skip completely empty rows
                if not mapped_row:
                    continue

                # Normalize value if present
                raw_value_str = mapped_row.get("value", "")
                dimension = mapped_row.get("dimension", "")
                if raw_value_str:
                    actual_value, raw_value = self._normalize_value(raw_value_str, dimension)
                else:
                    actual_value = 0.5
                    raw_value = ""

                # Detect direction
                direction = mapped_row.get("direction", "")
                if direction.lower() in VALID_DIRECTIONS:
                    actual_direction = direction.lower()
                else:
                    actual_direction = self._detect_direction(
                        actual_value,
                        mapped_row.get("raw_text", mapped_row.get("description", ""))
                    )

                # Validate dimension
                dim = dimension.lower().strip().replace(" ", "_") if dimension else ""
                if dim not in VALID_DIMENSIONS:
                    dim = ""

                now = datetime.now().isoformat()
                feedback_id = f"fb_{uuid.uuid4().hex[:12]}"

                metadata = {}
                if source_name:
                    metadata["source_name"] = source_name
                metadata["csv_row"] = row_count

                entry = FeedbackEntry(
                    feedback_id=feedback_id,
                    simulation_id=simulation_id,
                    source=FeedbackSource.CSV_UPLOAD,
                    segment=mapped_row.get("segment", ""),
                    dimension=dim,
                    metric_name=mapped_row.get("metric_name", ""),
                    actual_value=actual_value,
                    raw_value=raw_value,
                    actual_direction=actual_direction,
                    description=mapped_row.get("description", ""),
                    raw_text=mapped_row.get("raw_text"),
                    metadata=metadata,
                    mapped_prediction_ids=[],
                    created_at=now,
                    updated_at=now
                )

                FeedbackManager.add_feedback_entry(simulation_id, entry)
                entries.append(entry)

            self.logger.info(
                "CSV ingestion complete: %d entries created from %d rows",
                len(entries), row_count
            )

        except csv.Error as e:
            self.logger.error("CSV parsing error: %s", str(e))
        except Exception as e:
            self.logger.error("Unexpected error during CSV ingestion: %s", str(e))

        return entries

    def ingest_manual(
        self,
        simulation_id: str,
        entries_data: List[Dict]
    ) -> List[FeedbackEntry]:
        """
        Accept list of dicts with feedback data from frontend form.

        Args:
            simulation_id: Simulation ID to associate feedback with
            entries_data: List of dicts, each with: segment, dimension, metric_name,
                          value, direction, description

        Returns:
            List of created FeedbackEntry objects
        """
        self.logger.info(
            "Starting manual ingestion for simulation %s (%d entries)",
            simulation_id, len(entries_data)
        )

        entries = []

        for i, data in enumerate(entries_data):
            try:
                # Normalize value
                raw_value_str = str(data.get("value", ""))
                dimension = data.get("dimension", "")
                if raw_value_str:
                    actual_value, raw_value = self._normalize_value(raw_value_str, dimension)
                else:
                    actual_value = 0.5
                    raw_value = ""

                # Validate direction
                direction = str(data.get("direction", "") or "")
                if direction.lower() in VALID_DIRECTIONS:
                    actual_direction = direction.lower()
                else:
                    actual_direction = self._detect_direction(
                        actual_value,
                        data.get("description", "")
                    )

                # Validate dimension
                dim = dimension.lower().strip().replace(" ", "_") if dimension else ""
                if dim not in VALID_DIMENSIONS:
                    dim = ""

                now = datetime.now().isoformat()
                feedback_id = f"fb_{uuid.uuid4().hex[:12]}"

                entry = FeedbackEntry(
                    feedback_id=feedback_id,
                    simulation_id=simulation_id,
                    source=FeedbackSource.MANUAL_ENTRY,
                    segment=data.get("segment", ""),
                    dimension=dim,
                    metric_name=data.get("metric_name", ""),
                    actual_value=actual_value,
                    raw_value=raw_value,
                    actual_direction=actual_direction,
                    description=data.get("description", ""),
                    raw_text=data.get("raw_text"),
                    metadata=data.get("metadata", {}),
                    mapped_prediction_ids=[],
                    created_at=now,
                    updated_at=now
                )

                FeedbackManager.add_feedback_entry(simulation_id, entry)
                entries.append(entry)

            except Exception as e:
                self.logger.error(
                    "Error processing manual entry %d: %s", i, str(e)
                )

        self.logger.info(
            "Manual ingestion complete: %d entries created", len(entries)
        )

        return entries

    def _normalize_value(self, raw_value: str, dimension: str) -> Tuple[float, str]:
        """
        Convert various value formats to a 0-1 normalized scale.

        Handles:
            - Percentages: "72%" -> 0.72
            - Scales 1-10: "7" -> 0.7
            - Scales 1-5: "4" -> 0.8
            - NPS (-100 to 100): "25" -> 0.625
            - Raw decimals: "0.72" -> 0.72

        Args:
            raw_value: Original value string
            dimension: Dimension hint for context-aware normalization

        Returns:
            Tuple of (normalized_value, raw_value_string)
        """
        raw_str = str(raw_value).strip()

        if not raw_str:
            return 0.5, raw_str

        # Handle percentage format
        if raw_str.endswith("%"):
            try:
                pct = float(raw_str.rstrip("%"))
                normalized = max(0.0, min(1.0, pct / 100.0))
                return normalized, raw_str
            except ValueError:
                return 0.5, raw_str

        # Try to parse as a number
        try:
            num = float(raw_str)
        except ValueError:
            return 0.5, raw_str

        # Already in 0-1 range (raw decimal)
        if 0.0 <= num <= 1.0:
            return num, raw_str

        # NPS-style scores: range is -100 to 100
        if num < 0:
            # Assume NPS scale (-100 to 100) -> 0 to 1
            normalized = max(0.0, min(1.0, (num + 100) / 200.0))
            return normalized, raw_str

        # Scale 1-5
        if 1.0 <= num <= 5.0 and num == int(num):
            normalized = (num - 1.0) / 4.0
            return normalized, raw_str

        # Scale 1-10
        if 1.0 <= num <= 10.0:
            normalized = (num - 1.0) / 9.0
            return round(normalized, 4), raw_str

        # Large percentage without % sign (e.g., 72 meaning 72%)
        if 10.0 < num <= 100.0:
            normalized = num / 100.0
            return normalized, raw_str

        # Values above 100 — attempt NPS or other large scale
        if num > 100:
            return 1.0, raw_str

        return 0.5, raw_str

    def _detect_direction(self, value: float, raw_text: str = "") -> str:
        """
        Infer direction from value and optional text.

        Args:
            value: Normalized value (0-1)
            raw_text: Optional text for sentiment keyword analysis

        Returns:
            Direction string: "positive", "negative", "neutral", or "mixed"
        """
        # Check raw text for sentiment keywords first
        if raw_text:
            text_lower = raw_text.lower()
            words = set(text_lower.split())

            has_positive = bool(words.intersection(POSITIVE_KEYWORDS))
            has_negative = bool(words.intersection(NEGATIVE_KEYWORDS))

            if has_positive and has_negative:
                return "mixed"
            if has_positive:
                return "positive"
            if has_negative:
                return "negative"

        # Fall back to value-based detection
        if value > 0.6:
            return "positive"
        elif value < 0.4:
            return "negative"
        else:
            return "neutral"

    def _map_column_name(self, header: str) -> str:
        """
        Map common CSV header variations to standard field names.

        Args:
            header: Original CSV column header

        Returns:
            Standard field name, or empty string if no mapping found
        """
        normalized = header.strip().lower().replace("-", "_")

        # Direct lookup
        if normalized in COLUMN_MAPPINGS:
            return COLUMN_MAPPINGS[normalized]

        # Try with underscores replaced by spaces
        with_spaces = normalized.replace("_", " ")
        if with_spaces in COLUMN_MAPPINGS:
            return COLUMN_MAPPINGS[with_spaces]

        return ""
