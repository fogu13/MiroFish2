"""
Feedback Management
Stores real-world campaign feedback data for comparison against simulation predictions.
"""

import os
import json
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from enum import Enum
from dataclasses import dataclass, field
from ..config import Config


class FeedbackSource(str, Enum):
    """Feedback Source"""
    CSV_UPLOAD = "csv_upload"
    MANUAL_ENTRY = "manual_entry"
    SURVEY = "survey"
    SOCIAL_LISTENING = "social_listening"
    CRM = "crm"
    ANALYTICS = "analytics"


@dataclass
class FeedbackEntry:
    """Feedback Entry Data Model"""
    feedback_id: str
    simulation_id: str  # Links to the simulation/campaign this feedback is about
    source: FeedbackSource
    segment: str  # Mapped consumer segment (empty string if unmapped)
    dimension: str  # What aspect this measures (same dimensions as predictions)
    metric_name: str  # Specific metric name (e.g., "NPS score", "click-through rate")
    actual_value: float  # Normalized 0.0 to 1.0
    actual_direction: str  # "positive", "negative", "neutral", "mixed"
    description: str  # Human-readable description
    created_at: str
    updated_at: str

    # Optional fields
    raw_value: Optional[str] = None  # Original value before normalization
    raw_text: Optional[str] = None  # Original feedback text if applicable
    metadata: Dict[str, Any] = field(default_factory=dict)  # Source-specific metadata
    mapped_prediction_ids: List[str] = field(default_factory=list)  # Prediction IDs this feedback was matched to

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "feedback_id": self.feedback_id,
            "simulation_id": self.simulation_id,
            "source": self.source.value if isinstance(self.source, FeedbackSource) else self.source,
            "segment": self.segment,
            "dimension": self.dimension,
            "metric_name": self.metric_name,
            "actual_value": self.actual_value,
            "raw_value": self.raw_value,
            "actual_direction": self.actual_direction,
            "description": self.description,
            "raw_text": self.raw_text,
            "metadata": self.metadata,
            "mapped_prediction_ids": self.mapped_prediction_ids,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'FeedbackEntry':
        """Create from dictionary"""
        source = data.get('source', 'manual_entry')
        if isinstance(source, str):
            source = FeedbackSource(source)

        return cls(
            feedback_id=data['feedback_id'],
            simulation_id=data.get('simulation_id', ''),
            source=source,
            segment=data.get('segment', ''),
            dimension=data.get('dimension', ''),
            metric_name=data.get('metric_name', ''),
            actual_value=data.get('actual_value', 0.0),
            raw_value=data.get('raw_value'),
            actual_direction=data.get('actual_direction', 'neutral'),
            description=data.get('description', ''),
            raw_text=data.get('raw_text'),
            metadata=data.get('metadata', {}),
            mapped_prediction_ids=data.get('mapped_prediction_ids', []),
            created_at=data.get('created_at', ''),
            updated_at=data.get('updated_at', '')
        )


class FeedbackManager:
    """Feedback Manager - Handles persistent storage and retrieval of feedback entries"""

    # Feedback storage root directory
    FEEDBACK_DIR = os.path.join(Config.UPLOAD_FOLDER, 'feedback')

    @classmethod
    def _ensure_feedback_dir(cls):
        """Ensure the feedback directory exists"""
        os.makedirs(cls.FEEDBACK_DIR, exist_ok=True)

    @classmethod
    def _validate_id(cls, id_value: str, id_name: str = "id") -> str:
        """Validate that an ID is safe for use in file paths (no path traversal)"""
        if not id_value or not isinstance(id_value, str):
            raise ValueError(f"Invalid {id_name}: must be a non-empty string")
        if '..' in id_value or '/' in id_value or '\\' in id_value or '\0' in id_value:
            raise ValueError(f"Invalid {id_name}: contains forbidden characters")
        return id_value

    @classmethod
    def _get_simulation_dir(cls, simulation_id: str) -> str:
        """Get the simulation feedback directory path"""
        cls._validate_id(simulation_id, "simulation_id")
        return os.path.join(cls.FEEDBACK_DIR, simulation_id)

    @classmethod
    def _get_feedback_path(cls, simulation_id: str) -> str:
        """Get the feedback file path for a simulation"""
        return os.path.join(cls._get_simulation_dir(simulation_id), 'feedback.json')

    @classmethod
    def save_feedback_entries(cls, simulation_id: str, entries: List[FeedbackEntry]) -> None:
        """
        Save all feedback entries for a simulation

        Args:
            simulation_id: Simulation ID
            entries: List of FeedbackEntry objects
        """
        cls._ensure_feedback_dir()

        sim_dir = cls._get_simulation_dir(simulation_id)
        os.makedirs(sim_dir, exist_ok=True)

        feedback_path = cls._get_feedback_path(simulation_id)
        data = [e.to_dict() for e in entries]

        with open(feedback_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @classmethod
    def add_feedback_entry(cls, simulation_id: str, entry: FeedbackEntry) -> None:
        """
        Add a single feedback entry for a simulation

        Args:
            simulation_id: Simulation ID
            entry: FeedbackEntry object to add
        """
        entries = cls.get_feedback(simulation_id)
        entries.append(entry)
        cls.save_feedback_entries(simulation_id, entries)

    @classmethod
    def get_feedback(cls, simulation_id: str) -> List[FeedbackEntry]:
        """
        Get all feedback entries for a simulation

        Args:
            simulation_id: Simulation ID

        Returns:
            List of FeedbackEntry objects
        """
        feedback_path = cls._get_feedback_path(simulation_id)

        if not os.path.exists(feedback_path):
            return []

        with open(feedback_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return [FeedbackEntry.from_dict(item) for item in data]

    @classmethod
    def get_feedback_entry(cls, simulation_id: str, feedback_id: str) -> Optional[FeedbackEntry]:
        """
        Get a single feedback entry

        Args:
            simulation_id: Simulation ID
            feedback_id: Feedback ID

        Returns:
            FeedbackEntry object, or None if not found
        """
        entries = cls.get_feedback(simulation_id)

        for entry in entries:
            if entry.feedback_id == feedback_id:
                return entry

        return None

    @classmethod
    def update_feedback_entry(cls, simulation_id: str, feedback_id: str, updates: Dict[str, Any]) -> bool:
        """
        Partially update a feedback entry

        Args:
            simulation_id: Simulation ID
            feedback_id: Feedback ID
            updates: Dictionary of fields to update

        Returns:
            Whether the update was successful
        """
        entries = cls.get_feedback(simulation_id)

        # Fields that are allowed to be updated externally
        UPDATABLE_FIELDS = {
            'segment', 'dimension', 'metric_name', 'actual_value', 'raw_value',
            'actual_direction', 'description', 'raw_text', 'metadata',
            'mapped_prediction_ids', 'source',
        }

        for entry in entries:
            if entry.feedback_id == feedback_id:
                for key, value in updates.items():
                    if key not in UPDATABLE_FIELDS:
                        continue
                    if key == 'source' and isinstance(value, str):
                        value = FeedbackSource(value)
                    if hasattr(entry, key):
                        setattr(entry, key, value)
                entry.updated_at = datetime.now().isoformat()
                cls.save_feedback_entries(simulation_id, entries)
                return True

        return False

    @classmethod
    def delete_feedback_entry(cls, simulation_id: str, feedback_id: str) -> bool:
        """
        Delete a feedback entry

        Args:
            simulation_id: Simulation ID
            feedback_id: Feedback ID

        Returns:
            Whether the deletion was successful
        """
        entries = cls.get_feedback(simulation_id)
        original_count = len(entries)

        entries = [e for e in entries if e.feedback_id != feedback_id]

        if len(entries) == original_count:
            return False

        cls.save_feedback_entries(simulation_id, entries)
        return True

    @classmethod
    def list_simulations_with_feedback(cls) -> List[str]:
        """
        List simulation IDs that have feedback

        Returns:
            List of simulation IDs
        """
        cls._ensure_feedback_dir()

        simulation_ids = []
        for name in os.listdir(cls.FEEDBACK_DIR):
            sim_dir = os.path.join(cls.FEEDBACK_DIR, name)
            feedback_path = os.path.join(sim_dir, 'feedback.json')
            if os.path.isdir(sim_dir) and os.path.exists(feedback_path):
                simulation_ids.append(name)

        return simulation_ids
