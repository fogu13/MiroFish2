"""
Refinement Management
Tracks persona and simulation config adjustments derived from calibration data,
enabling the system to improve predictions over successive simulation cycles.
"""

import os
import json
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from enum import Enum
from dataclasses import dataclass, field
from ..config import Config


class RefinementStatus(str, Enum):
    """Refinement Status"""
    PENDING = "pending"
    APPLIED = "applied"
    SUPERSEDED = "superseded"


@dataclass
class RefinementAdjustment:
    """Refinement Adjustment Data Model"""
    adjustment_id: str
    entity_type: str  # Which agent type (e.g., "YoungConsumer", "BrandLoyalist")
    entity_name: str  # Specific entity name if applicable
    parameter: str  # Which config field to adjust (e.g., "sentiment_bias", "activity_level", "stance", "posts_per_hour", "active_hours", "influence_weight", "persona_traits")
    original_value: str  # Stringified original value
    adjusted_value: str  # Stringified new value
    adjustment_reason: str  # Why this adjustment was made (from calibration analysis)
    confidence: float  # 0.0 to 1.0, how confident the system is in this adjustment
    source_prediction_id: str  # Which prediction's calibration drove this
    source_calibration_id: str  # Which calibration result

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "adjustment_id": self.adjustment_id,
            "entity_type": self.entity_type,
            "entity_name": self.entity_name,
            "parameter": self.parameter,
            "original_value": self.original_value,
            "adjusted_value": self.adjusted_value,
            "adjustment_reason": self.adjustment_reason,
            "confidence": self.confidence,
            "source_prediction_id": self.source_prediction_id,
            "source_calibration_id": self.source_calibration_id
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RefinementAdjustment':
        """Create from dictionary"""
        return cls(
            adjustment_id=data['adjustment_id'],
            entity_type=data.get('entity_type', ''),
            entity_name=data.get('entity_name', ''),
            parameter=data.get('parameter', ''),
            original_value=data.get('original_value', ''),
            adjusted_value=data.get('adjusted_value', ''),
            adjustment_reason=data.get('adjustment_reason', ''),
            confidence=data.get('confidence', 0.0),
            source_prediction_id=data.get('source_prediction_id', ''),
            source_calibration_id=data.get('source_calibration_id', '')
        )


@dataclass
class RefinementSet:
    """Refinement Set Data Model"""
    refinement_id: str
    simulation_id: str  # The simulation whose calibration drove these refinements
    target_simulation_id: Optional[str]  # The next simulation these refinements should be applied to (empty until applied)
    status: RefinementStatus
    total_adjustments: int
    adjustments: List[RefinementAdjustment]
    summary: str  # Human-readable summary of what was refined and why
    segment_adjustments: Dict[str, int]  # Count of adjustments per segment
    accuracy_before: float  # Overall accuracy from calibration that triggered this
    expected_accuracy_improvement: float  # Estimated improvement
    created_at: str
    updated_at: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "refinement_id": self.refinement_id,
            "simulation_id": self.simulation_id,
            "target_simulation_id": self.target_simulation_id,
            "status": self.status.value if isinstance(self.status, RefinementStatus) else self.status,
            "total_adjustments": self.total_adjustments,
            "adjustments": [a.to_dict() for a in self.adjustments],
            "summary": self.summary,
            "segment_adjustments": self.segment_adjustments,
            "accuracy_before": self.accuracy_before,
            "expected_accuracy_improvement": self.expected_accuracy_improvement,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RefinementSet':
        """Create from dictionary"""
        status = data.get('status', 'pending')
        if isinstance(status, str):
            status = RefinementStatus(status)

        adjustments_data = data.get('adjustments', [])
        adjustments = [RefinementAdjustment.from_dict(a) for a in adjustments_data]

        return cls(
            refinement_id=data['refinement_id'],
            simulation_id=data.get('simulation_id', ''),
            target_simulation_id=data.get('target_simulation_id', None),
            status=status,
            total_adjustments=data.get('total_adjustments', 0),
            adjustments=adjustments,
            summary=data.get('summary', ''),
            segment_adjustments=data.get('segment_adjustments', {}),
            accuracy_before=data.get('accuracy_before', 0.0),
            expected_accuracy_improvement=data.get('expected_accuracy_improvement', 0.0),
            created_at=data.get('created_at', ''),
            updated_at=data.get('updated_at', '')
        )


class RefinementManager:
    """Refinement Manager - Handles persistent storage and retrieval of refinement sets"""

    # Refinement storage root directory
    REFINEMENTS_DIR = os.path.join(Config.UPLOAD_FOLDER, 'refinements')

    @classmethod
    def _ensure_refinements_dir(cls):
        """Ensure the refinements directory exists"""
        os.makedirs(cls.REFINEMENTS_DIR, exist_ok=True)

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
        """Get the simulation refinement directory path"""
        cls._validate_id(simulation_id, "simulation_id")
        return os.path.join(cls.REFINEMENTS_DIR, simulation_id)

    @classmethod
    def _get_refinement_path(cls, simulation_id: str) -> str:
        """Get the refinement file path for a simulation"""
        return os.path.join(cls._get_simulation_dir(simulation_id), 'refinement.json')

    @classmethod
    def save_refinement(cls, simulation_id: str, refinement: RefinementSet) -> None:
        """
        Save a refinement set for a simulation

        Args:
            simulation_id: Simulation ID
            refinement: RefinementSet object
        """
        cls._ensure_refinements_dir()

        sim_dir = cls._get_simulation_dir(simulation_id)
        os.makedirs(sim_dir, exist_ok=True)

        refinement_path = cls._get_refinement_path(simulation_id)

        with open(refinement_path, 'w', encoding='utf-8') as f:
            json.dump(refinement.to_dict(), f, ensure_ascii=False, indent=2)

    @classmethod
    def get_refinement(cls, simulation_id: str) -> Optional[RefinementSet]:
        """
        Get the refinement set for a simulation

        Args:
            simulation_id: Simulation ID

        Returns:
            RefinementSet object, or None if not found
        """
        refinement_path = cls._get_refinement_path(simulation_id)

        if not os.path.exists(refinement_path):
            return None

        with open(refinement_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return RefinementSet.from_dict(data)

    @classmethod
    def get_latest_refinement_for_entity_type(cls, entity_type: str) -> Optional[List[RefinementAdjustment]]:
        """
        Search across all refinements for the latest adjustments for a given entity type

        Args:
            entity_type: The agent type to search for (e.g., "YoungConsumer")

        Returns:
            List of RefinementAdjustment objects for the entity type, or None if not found
        """
        cls._ensure_refinements_dir()

        latest_refinement = None
        latest_created_at = ''

        for name in os.listdir(cls.REFINEMENTS_DIR):
            sim_dir = os.path.join(cls.REFINEMENTS_DIR, name)
            refinement_path = os.path.join(sim_dir, 'refinement.json')

            if not os.path.isdir(sim_dir) or not os.path.exists(refinement_path):
                continue

            with open(refinement_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            refinement = RefinementSet.from_dict(data)

            # Filter adjustments for the requested entity type
            entity_adjustments = [a for a in refinement.adjustments if a.entity_type == entity_type]

            if entity_adjustments and refinement.created_at > latest_created_at:
                latest_created_at = refinement.created_at
                latest_refinement = entity_adjustments

        return latest_refinement

    @classmethod
    def list_refinements(cls) -> List[Dict]:
        """
        List all refinement sets with summary info

        Returns:
            List of dicts with id, simulation_id, status, total_adjustments, accuracy_before, created_at
        """
        cls._ensure_refinements_dir()

        refinements = []
        for name in os.listdir(cls.REFINEMENTS_DIR):
            sim_dir = os.path.join(cls.REFINEMENTS_DIR, name)
            refinement_path = os.path.join(sim_dir, 'refinement.json')

            if not os.path.isdir(sim_dir) or not os.path.exists(refinement_path):
                continue

            with open(refinement_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            refinements.append({
                "refinement_id": data.get('refinement_id', ''),
                "simulation_id": data.get('simulation_id', ''),
                "status": data.get('status', ''),
                "total_adjustments": data.get('total_adjustments', 0),
                "accuracy_before": data.get('accuracy_before', 0.0),
                "created_at": data.get('created_at', '')
            })

        return refinements

    @classmethod
    def update_status(cls, simulation_id: str, status: RefinementStatus) -> bool:
        """
        Update the status of a refinement set

        Args:
            simulation_id: Simulation ID
            status: New RefinementStatus

        Returns:
            Whether the update was successful
        """
        refinement = cls.get_refinement(simulation_id)

        if refinement is None:
            return False

        refinement.status = status
        refinement.updated_at = datetime.now().isoformat()
        cls.save_refinement(simulation_id, refinement)
        return True
