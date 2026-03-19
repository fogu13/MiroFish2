"""
Recommendation and Ethical Review Management
Stores campaign activation recommendations with ethical annotations,
responsible targeting guardrails, and transparency reports.
"""

import os
import json
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from enum import Enum
from dataclasses import dataclass, field
from ..config import Config


class RecommendationType(str, Enum):
    """Recommendation Type"""
    MESSAGING = "messaging"
    TARGETING = "targeting"
    CHANNEL = "channel"
    TIMING = "timing"
    CREATIVE = "creative"
    BUDGET = "budget"


class RiskLevel(str, Enum):
    """Risk Level"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class EthicalFlag:
    """Ethical Flag Data Model"""
    flag_id: str
    flag_type: str  # "manipulative_targeting", "vulnerable_segment", "data_consent", "bias_detected", "transparency_gap", "dark_pattern", "over_personalization"
    severity: RiskLevel
    description: str
    affected_segments: List[str]
    mitigation: str
    resolved: bool

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "flag_id": self.flag_id,
            "flag_type": self.flag_type,
            "severity": self.severity.value if isinstance(self.severity, RiskLevel) else self.severity,
            "description": self.description,
            "affected_segments": self.affected_segments,
            "mitigation": self.mitigation,
            "resolved": self.resolved
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'EthicalFlag':
        """Create from dictionary"""
        severity = data.get('severity', 'low')
        if isinstance(severity, str):
            severity = RiskLevel(severity)

        return cls(
            flag_id=data['flag_id'],
            flag_type=data.get('flag_type', ''),
            severity=severity,
            description=data.get('description', ''),
            affected_segments=data.get('affected_segments', []),
            mitigation=data.get('mitigation', ''),
            resolved=data.get('resolved', False)
        )


@dataclass
class Recommendation:
    """Recommendation Data Model"""
    recommendation_id: str
    simulation_id: str
    recommendation_type: RecommendationType
    title: str
    description: str
    target_segments: List[str]
    priority: int  # 1 (highest) to 5 (lowest)
    impact_estimate: str
    evidence: str
    ethical_flags: List[EthicalFlag]
    implementation_notes: str
    created_at: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "recommendation_id": self.recommendation_id,
            "simulation_id": self.simulation_id,
            "recommendation_type": self.recommendation_type.value if isinstance(self.recommendation_type, RecommendationType) else self.recommendation_type,
            "title": self.title,
            "description": self.description,
            "target_segments": self.target_segments,
            "priority": self.priority,
            "impact_estimate": self.impact_estimate,
            "evidence": self.evidence,
            "ethical_flags": [f.to_dict() for f in self.ethical_flags],
            "implementation_notes": self.implementation_notes,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Recommendation':
        """Create from dictionary"""
        recommendation_type = data.get('recommendation_type', 'messaging')
        if isinstance(recommendation_type, str):
            recommendation_type = RecommendationType(recommendation_type)

        ethical_flags = [
            EthicalFlag.from_dict(f) for f in data.get('ethical_flags', [])
        ]

        return cls(
            recommendation_id=data['recommendation_id'],
            simulation_id=data.get('simulation_id', ''),
            recommendation_type=recommendation_type,
            title=data.get('title', ''),
            description=data.get('description', ''),
            target_segments=data.get('target_segments', []),
            priority=data.get('priority', 3),
            impact_estimate=data.get('impact_estimate', ''),
            evidence=data.get('evidence', ''),
            ethical_flags=ethical_flags,
            implementation_notes=data.get('implementation_notes', ''),
            created_at=data.get('created_at', '')
        )


@dataclass
class EthicalReview:
    """Ethical Review Data Model"""
    review_id: str
    simulation_id: str
    total_recommendations: int
    flagged_recommendations: int
    overall_risk_level: RiskLevel
    flags_by_type: Dict[str, int]
    flags_by_severity: Dict[str, int]
    transparency_score: float  # 0.0 to 1.0
    bias_assessment: str
    consent_compliance: str
    summary: str
    created_at: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "review_id": self.review_id,
            "simulation_id": self.simulation_id,
            "total_recommendations": self.total_recommendations,
            "flagged_recommendations": self.flagged_recommendations,
            "overall_risk_level": self.overall_risk_level.value if isinstance(self.overall_risk_level, RiskLevel) else self.overall_risk_level,
            "flags_by_type": self.flags_by_type,
            "flags_by_severity": self.flags_by_severity,
            "transparency_score": self.transparency_score,
            "bias_assessment": self.bias_assessment,
            "consent_compliance": self.consent_compliance,
            "summary": self.summary,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'EthicalReview':
        """Create from dictionary"""
        overall_risk_level = data.get('overall_risk_level', 'low')
        if isinstance(overall_risk_level, str):
            overall_risk_level = RiskLevel(overall_risk_level)

        return cls(
            review_id=data['review_id'],
            simulation_id=data.get('simulation_id', ''),
            total_recommendations=data.get('total_recommendations', 0),
            flagged_recommendations=data.get('flagged_recommendations', 0),
            overall_risk_level=overall_risk_level,
            flags_by_type=data.get('flags_by_type', {}),
            flags_by_severity=data.get('flags_by_severity', {}),
            transparency_score=data.get('transparency_score', 0.0),
            bias_assessment=data.get('bias_assessment', ''),
            consent_compliance=data.get('consent_compliance', ''),
            summary=data.get('summary', ''),
            created_at=data.get('created_at', '')
        )


class RecommendationManager:
    """Recommendation Manager - Handles persistent storage and retrieval of recommendations"""

    # Recommendation storage root directory
    RECOMMENDATIONS_DIR = os.path.join(Config.UPLOAD_FOLDER, 'recommendations')

    @classmethod
    def _ensure_recommendations_dir(cls):
        """Ensure the recommendations directory exists"""
        os.makedirs(cls.RECOMMENDATIONS_DIR, exist_ok=True)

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
        """Get the simulation recommendations directory path"""
        cls._validate_id(simulation_id, "simulation_id")
        return os.path.join(cls.RECOMMENDATIONS_DIR, simulation_id)

    @classmethod
    def _get_recommendations_path(cls, simulation_id: str) -> str:
        """Get the recommendations file path for a simulation"""
        return os.path.join(cls._get_simulation_dir(simulation_id), 'recommendations.json')

    @classmethod
    def _get_ethical_review_path(cls, simulation_id: str) -> str:
        """Get the ethical review file path for a simulation"""
        return os.path.join(cls._get_simulation_dir(simulation_id), 'ethical_review.json')

    @classmethod
    def save_recommendations(cls, simulation_id: str, recommendations: List[Recommendation]) -> None:
        """
        Save all recommendations for a simulation

        Args:
            simulation_id: Simulation ID
            recommendations: List of Recommendation objects
        """
        cls._ensure_recommendations_dir()

        sim_dir = cls._get_simulation_dir(simulation_id)
        os.makedirs(sim_dir, exist_ok=True)

        recommendations_path = cls._get_recommendations_path(simulation_id)
        data = [r.to_dict() for r in recommendations]

        with open(recommendations_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @classmethod
    def save_ethical_review(cls, simulation_id: str, review: EthicalReview) -> None:
        """
        Save ethical review for a simulation

        Args:
            simulation_id: Simulation ID
            review: EthicalReview object
        """
        cls._ensure_recommendations_dir()

        sim_dir = cls._get_simulation_dir(simulation_id)
        os.makedirs(sim_dir, exist_ok=True)

        review_path = cls._get_ethical_review_path(simulation_id)

        with open(review_path, 'w', encoding='utf-8') as f:
            json.dump(review.to_dict(), f, ensure_ascii=False, indent=2)

    @classmethod
    def get_recommendations(cls, simulation_id: str) -> List[Recommendation]:
        """
        Get all recommendations for a simulation

        Args:
            simulation_id: Simulation ID

        Returns:
            List of Recommendation objects
        """
        recommendations_path = cls._get_recommendations_path(simulation_id)

        if not os.path.exists(recommendations_path):
            return []

        with open(recommendations_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return [Recommendation.from_dict(item) for item in data]

    @classmethod
    def get_ethical_review(cls, simulation_id: str) -> Optional[EthicalReview]:
        """
        Get ethical review for a simulation

        Args:
            simulation_id: Simulation ID

        Returns:
            EthicalReview object, or None if not found
        """
        review_path = cls._get_ethical_review_path(simulation_id)

        if not os.path.exists(review_path):
            return None

        with open(review_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return EthicalReview.from_dict(data)

    @classmethod
    def list_simulations_with_recommendations(cls) -> List[str]:
        """
        List simulation IDs that have recommendations

        Returns:
            List of simulation IDs
        """
        cls._ensure_recommendations_dir()

        simulation_ids = []
        for name in os.listdir(cls.RECOMMENDATIONS_DIR):
            sim_dir = os.path.join(cls.RECOMMENDATIONS_DIR, name)
            recommendations_path = os.path.join(sim_dir, 'recommendations.json')
            if os.path.isdir(sim_dir) and os.path.exists(recommendations_path):
                simulation_ids.append(name)

        return simulation_ids
