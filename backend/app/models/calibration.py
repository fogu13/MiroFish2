"""
Calibration Management
Stores calibration results comparing simulation predictions against real-world feedback.
"""

import os
import json
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from enum import Enum
from dataclasses import dataclass, field
from ..config import Config


class CalibrationStatus(str, Enum):
    """Calibration Status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class CalibrationResult:
    """Calibration Result Data Model"""
    calibration_id: str
    simulation_id: str
    prediction_id: str
    feedback_ids: List[str]  # Feedback entries used for this calibration
    predicted_value: float
    actual_value: float
    deviation: float  # Absolute difference
    accuracy_score: float  # 0.0 to 1.0 (1.0 = perfect prediction)
    direction_match: bool  # Whether predicted and actual direction matched
    analysis: str  # LLM-generated analysis of why prediction was right/wrong
    recommendations: List[str]  # Suggestions for improving future predictions
    created_at: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "calibration_id": self.calibration_id,
            "simulation_id": self.simulation_id,
            "prediction_id": self.prediction_id,
            "feedback_ids": self.feedback_ids,
            "predicted_value": self.predicted_value,
            "actual_value": self.actual_value,
            "deviation": self.deviation,
            "accuracy_score": self.accuracy_score,
            "direction_match": self.direction_match,
            "analysis": self.analysis,
            "recommendations": self.recommendations,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CalibrationResult':
        """Create from dictionary"""
        return cls(
            calibration_id=data['calibration_id'],
            simulation_id=data.get('simulation_id', ''),
            prediction_id=data.get('prediction_id', ''),
            feedback_ids=data.get('feedback_ids', []),
            predicted_value=data.get('predicted_value', 0.0),
            actual_value=data.get('actual_value', 0.0),
            deviation=data.get('deviation', 0.0),
            accuracy_score=data.get('accuracy_score', 0.0),
            direction_match=data.get('direction_match', False),
            analysis=data.get('analysis', ''),
            recommendations=data.get('recommendations', []),
            created_at=data.get('created_at', '')
        )


@dataclass
class CalibrationSummary:
    """Calibration Summary Data Model"""
    summary_id: str
    simulation_id: str
    total_predictions: int
    calibrated_predictions: int
    overall_accuracy: float  # Average accuracy across all calibrated predictions
    direction_accuracy: float  # Percentage of correct direction predictions
    strongest_segments: List[str]  # Segments where predictions were most accurate
    weakest_segments: List[str]  # Segments where predictions were least accurate
    key_insights: List[str]  # LLM-generated insights about prediction quality
    improvement_suggestions: List[str]  # Actionable suggestions for next simulation
    created_at: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "summary_id": self.summary_id,
            "simulation_id": self.simulation_id,
            "total_predictions": self.total_predictions,
            "calibrated_predictions": self.calibrated_predictions,
            "overall_accuracy": self.overall_accuracy,
            "direction_accuracy": self.direction_accuracy,
            "strongest_segments": self.strongest_segments,
            "weakest_segments": self.weakest_segments,
            "key_insights": self.key_insights,
            "improvement_suggestions": self.improvement_suggestions,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CalibrationSummary':
        """Create from dictionary"""
        return cls(
            summary_id=data['summary_id'],
            simulation_id=data.get('simulation_id', ''),
            total_predictions=data.get('total_predictions', 0),
            calibrated_predictions=data.get('calibrated_predictions', 0),
            overall_accuracy=data.get('overall_accuracy', 0.0),
            direction_accuracy=data.get('direction_accuracy', 0.0),
            strongest_segments=data.get('strongest_segments', []),
            weakest_segments=data.get('weakest_segments', []),
            key_insights=data.get('key_insights', []),
            improvement_suggestions=data.get('improvement_suggestions', []),
            created_at=data.get('created_at', '')
        )


class CalibrationManager:
    """Calibration Manager - Handles persistent storage and retrieval of calibration results"""

    # Calibration storage root directory
    CALIBRATION_DIR = os.path.join(Config.UPLOAD_FOLDER, 'calibrations')

    @classmethod
    def _ensure_calibration_dir(cls):
        """Ensure the calibrations directory exists"""
        os.makedirs(cls.CALIBRATION_DIR, exist_ok=True)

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
        """Get the simulation calibration directory path"""
        cls._validate_id(simulation_id, "simulation_id")
        return os.path.join(cls.CALIBRATION_DIR, simulation_id)

    @classmethod
    def _get_results_path(cls, simulation_id: str) -> str:
        """Get the calibration results file path for a simulation"""
        return os.path.join(cls._get_simulation_dir(simulation_id), 'results.json')

    @classmethod
    def _get_summary_path(cls, simulation_id: str) -> str:
        """Get the calibration summary file path for a simulation"""
        return os.path.join(cls._get_simulation_dir(simulation_id), 'summary.json')

    @classmethod
    def save_results(cls, simulation_id: str, results: List[CalibrationResult]) -> None:
        """
        Save calibration results for a simulation

        Args:
            simulation_id: Simulation ID
            results: List of CalibrationResult objects
        """
        cls._ensure_calibration_dir()

        sim_dir = cls._get_simulation_dir(simulation_id)
        os.makedirs(sim_dir, exist_ok=True)

        results_path = cls._get_results_path(simulation_id)
        data = [r.to_dict() for r in results]

        with open(results_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @classmethod
    def save_summary(cls, simulation_id: str, summary: CalibrationSummary) -> None:
        """
        Save calibration summary for a simulation

        Args:
            simulation_id: Simulation ID
            summary: CalibrationSummary object
        """
        cls._ensure_calibration_dir()

        sim_dir = cls._get_simulation_dir(simulation_id)
        os.makedirs(sim_dir, exist_ok=True)

        summary_path = cls._get_summary_path(simulation_id)

        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary.to_dict(), f, ensure_ascii=False, indent=2)

    @classmethod
    def get_results(cls, simulation_id: str) -> List[CalibrationResult]:
        """
        Get all calibration results for a simulation

        Args:
            simulation_id: Simulation ID

        Returns:
            List of CalibrationResult objects
        """
        results_path = cls._get_results_path(simulation_id)

        if not os.path.exists(results_path):
            return []

        with open(results_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return [CalibrationResult.from_dict(item) for item in data]

    @classmethod
    def get_summary(cls, simulation_id: str) -> Optional[CalibrationSummary]:
        """
        Get calibration summary for a simulation

        Args:
            simulation_id: Simulation ID

        Returns:
            CalibrationSummary object, or None if not found
        """
        summary_path = cls._get_summary_path(simulation_id)

        if not os.path.exists(summary_path):
            return None

        with open(summary_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return CalibrationSummary.from_dict(data)

    @classmethod
    def list_calibrated_simulations(cls) -> List[str]:
        """
        List simulation IDs that have calibration results

        Returns:
            List of simulation IDs
        """
        cls._ensure_calibration_dir()

        simulation_ids = []
        for name in os.listdir(cls.CALIBRATION_DIR):
            sim_dir = os.path.join(cls.CALIBRATION_DIR, name)
            results_path = os.path.join(sim_dir, 'results.json')
            if os.path.isdir(sim_dir) and os.path.exists(results_path):
                simulation_ids.append(name)

        return simulation_ids
