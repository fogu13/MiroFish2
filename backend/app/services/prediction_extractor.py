"""
Prediction Extractor Service
Extracts structured, measurable predictions from simulation reports using LLM analysis.
"""

import os
import json
import uuid
from datetime import datetime
from typing import Dict, Any, List

from ..config import Config
from ..utils.llm_client import LLMClient
from ..utils.logger import get_logger
from ..models.prediction import Prediction, PredictionStatus, PredictionManager

logger = get_logger('mirofish.prediction_extractor')


# Valid dimensions for predictions
VALID_DIMENSIONS = {
    "sentiment", "engagement", "conversion",
    "awareness", "brand_perception", "purchase_intent"
}

# Valid directions for predictions
VALID_DIRECTIONS = {"positive", "negative", "neutral", "mixed"}

# Maximum report content length sent to LLM
MAX_REPORT_LENGTH = 12000


EXTRACTION_SYSTEM_PROMPT = """\
You are an expert marketing analytics system that extracts structured, measurable predictions \
from simulation reports.

Your task is to read a simulation report and extract concrete, measurable predictions about \
consumer segment behavior. Each prediction is a specific claim about how a particular \
consumer segment will respond to the campaign across a measurable dimension.

**Important: You must output valid JSON format data. Do not output anything else.**

## What is a Prediction?

A prediction is a measurable claim about a specific consumer segment's behavior along a \
specific dimension. Predictions must be:
- Tied to a named consumer segment mentioned in the report
- Measurable on a 0-1 scale (where 0 is extremely negative/low and 1 is extremely positive/high)
- Supported by evidence directly quoted or paraphrased from the report
- Assigned a confidence level reflecting how strongly the report supports the claim

## Dimensions

Extract predictions across these dimensions where the report provides evidence:
- **sentiment**: Overall emotional reaction (positive/negative/neutral/mixed)
- **engagement**: Level of interaction, sharing, discussion
- **conversion**: Likelihood of taking desired action (purchase, sign-up, etc.)
- **awareness**: Brand/campaign awareness and recall
- **brand_perception**: How the brand image is affected
- **purchase_intent**: Likelihood of future purchase

## Output Format

Output a JSON object with a "predictions" array. Each prediction must have:
- `segment`: The consumer segment name (exactly as referenced in the report)
- `dimension`: One of "sentiment", "engagement", "conversion", "awareness", "brand_perception", "purchase_intent"
- `claim`: A clear, human-readable sentence describing the prediction
- `predicted_value`: A float between 0.0 and 1.0 representing the predicted measurement
- `predicted_direction`: One of "positive", "negative", "neutral", "mixed"
- `confidence`: A float between 0.0 and 1.0 representing how confident this prediction is based on the evidence
- `evidence`: A relevant quote or paraphrase from the report that supports this prediction

## Rules

1. Extract predictions for ALL consumer segments mentioned in the report
2. For each segment, try to extract predictions across multiple dimensions (not just one)
3. Extract between 5 and 20 predictions total — aim for comprehensive coverage
4. Each prediction must be grounded in specific report content (the evidence field)
5. Do not invent segments or claims not supported by the report
6. predicted_value should reflect the intensity: 0.5 is neutral, above 0.5 is positive, below 0.5 is negative
7. confidence should reflect how explicitly the report supports the claim: direct data = high confidence, implied = lower

Example output:
```json
{
  "predictions": [
    {
      "segment": "Young Urban Professionals",
      "dimension": "sentiment",
      "claim": "Young urban professionals will show predominantly positive sentiment toward the campaign's sustainability messaging",
      "predicted_value": 0.72,
      "predicted_direction": "positive",
      "confidence": 0.8,
      "evidence": "Simulation showed 72% positive reactions from this segment when exposed to eco-friendly packaging content"
    }
  ]
}
```"""

EXTRACTION_USER_PROMPT_TEMPLATE = """\
## Simulation Report

{report_content}

---

Based on the report above, extract all measurable predictions about consumer segment behavior.

Remember:
- Cover ALL segments mentioned in the report
- Extract predictions across multiple dimensions per segment where evidence exists
- Provide between 5 and 20 predictions total
- Every prediction must include supporting evidence from the report
- Output valid JSON with a "predictions" array"""


class PredictionExtractor:
    """
    Prediction Extractor
    Extracts structured, measurable predictions from simulation reports using LLM analysis.
    """

    def __init__(self, llm_client: LLMClient = None):
        """
        Initialize PredictionExtractor

        Args:
            llm_client: LLM client (optional, creates default if not provided)
        """
        self.llm = llm_client or LLMClient()
        logger.info("PredictionExtractor initialized")

    def extract_predictions(self, simulation_id: str, report_id: str) -> List[Prediction]:
        """
        Extract structured predictions from a simulation report.

        Reads the report markdown and metadata, uses LLM to extract predictions,
        creates Prediction objects, and saves them via PredictionManager.

        Args:
            simulation_id: Simulation ID
            report_id: Report ID

        Returns:
            List of extracted Prediction objects

        Raises:
            ValueError: If report files are missing or unreadable
        """
        logger.info(f"Extracting predictions: simulation_id={simulation_id}, report_id={report_id}")

        # Validate IDs to prevent path traversal
        for id_val, id_name in [(simulation_id, "simulation_id"), (report_id, "report_id")]:
            if not id_val or not isinstance(id_val, str):
                raise ValueError(f"Invalid {id_name}: must be a non-empty string")
            if '..' in id_val or '/' in id_val or '\\' in id_val or '\0' in id_val:
                raise ValueError(f"Invalid {id_name}: contains forbidden characters")

        # Read report markdown
        report_path = os.path.join(
            Config.UPLOAD_FOLDER, 'reports', report_id, 'report.md'
        )
        if not os.path.exists(report_path):
            # Also check full_report.md (the standard filename used by ReportManager)
            alt_path = os.path.join(
                Config.UPLOAD_FOLDER, 'reports', report_id, 'full_report.md'
            )
            if os.path.exists(alt_path):
                report_path = alt_path
            else:
                raise ValueError(
                    f"Report file not found for report_id={report_id}"
                )

        with open(report_path, 'r', encoding='utf-8') as f:
            report_content = f.read()

        logger.info(f"Report loaded: {len(report_content)} characters")

        # Read report meta for additional context
        meta_path = os.path.join(
            Config.UPLOAD_FOLDER, 'reports', report_id, 'meta.json'
        )
        meta = {}
        if os.path.exists(meta_path):
            with open(meta_path, 'r', encoding='utf-8') as f:
                meta = json.load(f)
            logger.info(f"Report meta loaded: status={meta.get('status', 'unknown')}")
        else:
            logger.warning(f"Report meta not found at {meta_path}, proceeding without meta")

        # Extract predictions via LLM
        raw_predictions = self._extract_via_llm(report_content, simulation_id, report_id)
        logger.info(f"LLM returned {len(raw_predictions)} raw predictions")

        # Create Prediction objects
        now = datetime.now().isoformat()
        predictions = []

        for pred_data in raw_predictions:
            prediction_id = f"pred_{uuid.uuid4().hex[:12]}"

            prediction = Prediction(
                prediction_id=prediction_id,
                simulation_id=simulation_id,
                report_id=report_id,
                segment=pred_data.get('segment', ''),
                dimension=pred_data.get('dimension', ''),
                claim=pred_data.get('claim', ''),
                predicted_value=pred_data.get('predicted_value', 0.5),
                predicted_direction=pred_data.get('predicted_direction', 'neutral'),
                confidence=pred_data.get('confidence', 0.5),
                evidence=pred_data.get('evidence', ''),
                status=PredictionStatus.EXTRACTED,
                created_at=now,
                updated_at=now
            )
            predictions.append(prediction)

        # Save via PredictionManager
        PredictionManager.save_predictions(simulation_id, predictions)
        logger.info(f"Saved {len(predictions)} predictions for simulation_id={simulation_id}")

        return predictions

    def _extract_via_llm(
        self,
        report_content: str,
        simulation_id: str,
        report_id: str
    ) -> List[Dict]:
        """
        Use LLM to extract structured predictions from report content.

        Args:
            report_content: The report markdown content
            simulation_id: Simulation ID (for logging)
            report_id: Report ID (for logging)

        Returns:
            List of prediction dictionaries
        """
        # Truncate report if too long
        if len(report_content) > MAX_REPORT_LENGTH:
            logger.info(
                f"Report content truncated from {len(report_content)} to {MAX_REPORT_LENGTH} chars"
            )
            report_content = report_content[:MAX_REPORT_LENGTH]

        # Build messages
        messages = self._build_extraction_prompt(report_content)

        # Call LLM
        logger.info("Calling LLM for prediction extraction...")
        result = self.llm.chat_json(
            messages=messages,
            temperature=0.3,
            max_tokens=4096
        )

        # Validate and clean output
        predictions = self._validate_predictions(result)

        return predictions

    def _build_extraction_prompt(self, report_content: str) -> List[Dict[str, str]]:
        """
        Build the messages list for the LLM extraction call.

        Args:
            report_content: The report markdown content

        Returns:
            List of message dicts with role and content
        """
        user_content = EXTRACTION_USER_PROMPT_TEMPLATE.format(
            report_content=report_content
        )

        return [
            {"role": "system", "content": EXTRACTION_SYSTEM_PROMPT},
            {"role": "user", "content": user_content}
        ]

    def _validate_predictions(self, result: Dict[str, Any]) -> List[Dict]:
        """
        Validate and clean LLM output predictions.

        Ensures each prediction has required fields with valid values.

        Args:
            result: Raw LLM JSON output

        Returns:
            List of validated prediction dictionaries
        """
        if not isinstance(result, dict):
            logger.warning(f"LLM returned non-dict result: {type(result)}")
            return []

        raw_predictions = result.get('predictions', [])
        if not isinstance(raw_predictions, list):
            logger.warning(f"LLM 'predictions' field is not a list: {type(raw_predictions)}")
            return []

        validated = []
        for i, pred in enumerate(raw_predictions):
            if not isinstance(pred, dict):
                logger.warning(f"Prediction {i} is not a dict, skipping")
                continue

            # Validate required string fields
            segment = str(pred.get('segment', '')).strip()
            dimension = str(pred.get('dimension', '')).strip().lower()
            claim = str(pred.get('claim', '')).strip()
            evidence = str(pred.get('evidence', '')).strip()
            predicted_direction = str(pred.get('predicted_direction', 'neutral')).strip().lower()

            if not segment or not claim:
                logger.warning(f"Prediction {i} missing segment or claim, skipping")
                continue

            # Validate dimension
            if dimension not in VALID_DIMENSIONS:
                logger.warning(
                    f"Prediction {i} has invalid dimension '{dimension}', defaulting to 'sentiment'"
                )
                dimension = "sentiment"

            # Validate direction
            if predicted_direction not in VALID_DIRECTIONS:
                logger.warning(
                    f"Prediction {i} has invalid direction '{predicted_direction}', defaulting to 'neutral'"
                )
                predicted_direction = "neutral"

            # Validate numeric fields
            predicted_value = self._clamp_float(pred.get('predicted_value', 0.5), 0.0, 1.0)
            confidence = self._clamp_float(pred.get('confidence', 0.5), 0.0, 1.0)

            validated.append({
                'segment': segment,
                'dimension': dimension,
                'claim': claim,
                'predicted_value': predicted_value,
                'predicted_direction': predicted_direction,
                'confidence': confidence,
                'evidence': evidence
            })

        logger.info(f"Validated {len(validated)}/{len(raw_predictions)} predictions")
        return validated

    @staticmethod
    def _clamp_float(value: Any, min_val: float, max_val: float) -> float:
        """
        Clamp a value to a float within [min_val, max_val].

        Args:
            value: Input value (may be string, int, float, or None)
            min_val: Minimum allowed value
            max_val: Maximum allowed value

        Returns:
            Clamped float value
        """
        try:
            value = float(value)
        except (TypeError, ValueError):
            return (min_val + max_val) / 2.0
        return max(min_val, min(max_val, value))
