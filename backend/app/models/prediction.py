"""
Prediction Management
Stores structured predictions extracted from simulation reports for later calibration against real-world feedback.
"""

import os
import json
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from enum import Enum
from dataclasses import dataclass, field
from ..config import Config


class PredictionStatus(str, Enum):
    """Prediction Status"""
    EXTRACTED = "extracted"
    AWAITING_FEEDBACK = "awaiting_feedback"
    CALIBRATED = "calibrated"


@dataclass
class Prediction:
    """Prediction Data Model"""
    prediction_id: str
    simulation_id: str
    report_id: str
    segment: str
    dimension: str  # "sentiment", "engagement", "conversion", "awareness", "brand_perception", "purchase_intent"
    claim: str  # Human-readable prediction text
    predicted_value: float  # Normalized 0.0 to 1.0
    predicted_direction: str  # "positive", "negative", "neutral", "mixed"
    confidence: float  # 0.0 to 1.0
    evidence: str  # Supporting context from the report
    status: PredictionStatus
    created_at: str
    updated_at: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "prediction_id": self.prediction_id,
            "simulation_id": self.simulation_id,
            "report_id": self.report_id,
            "segment": self.segment,
            "dimension": self.dimension,
            "claim": self.claim,
            "predicted_value": self.predicted_value,
            "predicted_direction": self.predicted_direction,
            "confidence": self.confidence,
            "evidence": self.evidence,
            "status": self.status.value if isinstance(self.status, PredictionStatus) else self.status,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Prediction':
        """Create from dictionary"""
        status = data.get('status', 'extracted')
        if isinstance(status, str):
            status = PredictionStatus(status)

        return cls(
            prediction_id=data['prediction_id'],
            simulation_id=data.get('simulation_id', ''),
            report_id=data.get('report_id', ''),
            segment=data.get('segment', ''),
            dimension=data.get('dimension', ''),
            claim=data.get('claim', ''),
            predicted_value=data.get('predicted_value', 0.0),
            predicted_direction=data.get('predicted_direction', 'neutral'),
            confidence=data.get('confidence', 0.0),
            evidence=data.get('evidence', ''),
            status=status,
            created_at=data.get('created_at', ''),
            updated_at=data.get('updated_at', '')
        )


class PredictionManager:
    """Prediction Manager - Handles persistent storage and retrieval of predictions"""

    # Prediction storage root directory
    PREDICTIONS_DIR = os.path.join(Config.UPLOAD_FOLDER, 'predictions')

    @classmethod
    def _ensure_predictions_dir(cls):
        """Ensure the predictions directory exists"""
        os.makedirs(cls.PREDICTIONS_DIR, exist_ok=True)

    @classmethod
    def _validate_id(cls, id_value: str, id_name: str = "id") -> str:
        """Validate that an ID is safe for use in file paths (no path traversal)"""
        if not id_value or not isinstance(id_value, str):
            raise ValueError(f"Invalid {id_name}: must be a non-empty string")
        # Block path traversal characters
        if '..' in id_value or '/' in id_value or '\\' in id_value or '\0' in id_value:
            raise ValueError(f"Invalid {id_name}: contains forbidden characters")
        return id_value

    @classmethod
    def _get_simulation_dir(cls, simulation_id: str) -> str:
        """Get the simulation predictions directory path"""
        cls._validate_id(simulation_id, "simulation_id")
        return os.path.join(cls.PREDICTIONS_DIR, simulation_id)

    @classmethod
    def _get_predictions_path(cls, simulation_id: str) -> str:
        """Get the predictions file path for a simulation"""
        return os.path.join(cls._get_simulation_dir(simulation_id), 'predictions.json')

    @classmethod
    def save_predictions(cls, simulation_id: str, predictions: List[Prediction]) -> None:
        """
        Save all predictions for a simulation

        Args:
            simulation_id: Simulation ID
            predictions: List of Prediction objects
        """
        cls._ensure_predictions_dir()

        sim_dir = cls._get_simulation_dir(simulation_id)
        os.makedirs(sim_dir, exist_ok=True)

        predictions_path = cls._get_predictions_path(simulation_id)
        data = [p.to_dict() for p in predictions]

        with open(predictions_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @classmethod
    def get_predictions(cls, simulation_id: str) -> List[Prediction]:
        """
        Get all predictions for a simulation

        Args:
            simulation_id: Simulation ID

        Returns:
            List of Prediction objects
        """
        predictions_path = cls._get_predictions_path(simulation_id)

        if not os.path.exists(predictions_path):
            return []

        with open(predictions_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return [Prediction.from_dict(item) for item in data]

    @classmethod
    def get_prediction(cls, simulation_id: str, prediction_id: str) -> Optional[Prediction]:
        """
        Get a single prediction

        Args:
            simulation_id: Simulation ID
            prediction_id: Prediction ID

        Returns:
            Prediction object, or None if not found
        """
        predictions = cls.get_predictions(simulation_id)

        for prediction in predictions:
            if prediction.prediction_id == prediction_id:
                return prediction

        return None

    @classmethod
    def update_prediction_status(cls, simulation_id: str, prediction_id: str, status: PredictionStatus) -> bool:
        """
        Update the status of a prediction

        Args:
            simulation_id: Simulation ID
            prediction_id: Prediction ID
            status: New PredictionStatus

        Returns:
            Whether the update was successful
        """
        predictions = cls.get_predictions(simulation_id)

        for prediction in predictions:
            if prediction.prediction_id == prediction_id:
                prediction.status = status
                prediction.updated_at = datetime.now().isoformat()
                cls.save_predictions(simulation_id, predictions)
                return True

        return False

    @classmethod
    def list_simulations_with_predictions(cls) -> List[str]:
        """
        List simulation IDs that have predictions

        Returns:
            List of simulation IDs
        """
        cls._ensure_predictions_dir()

        simulation_ids = []
        for name in os.listdir(cls.PREDICTIONS_DIR):
            sim_dir = os.path.join(cls.PREDICTIONS_DIR, name)
            predictions_path = os.path.join(sim_dir, 'predictions.json')
            if os.path.isdir(sim_dir) and os.path.exists(predictions_path):
                simulation_ids.append(name)

        return simulation_ids
