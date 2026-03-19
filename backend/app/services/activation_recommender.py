"""
Activation Recommender Service
Generates actionable campaign activation recommendations from calibration insights.
Helps marketers understand what worked, what didn't, and what to change —
with a focus on responsible, evidence-based suggestions.
"""

import uuid
from datetime import datetime
from typing import Dict, Any, List

from ..utils.llm_client import LLMClient
from ..utils.logger import get_logger
from ..models.calibration import CalibrationResult, CalibrationSummary, CalibrationManager
from ..models.prediction import Prediction, PredictionManager
from ..models.feedback import FeedbackEntry, FeedbackManager
from ..models.recommendation import (
    Recommendation, RecommendationType, RecommendationManager
)

logger = get_logger('mirofish.activation_recommender')

# Valid recommendation types for validation
VALID_RECOMMENDATION_TYPES = {t.value for t in RecommendationType}


class ActivationRecommender:
    """
    Activation Recommender
    Generates actionable campaign activation recommendations from calibration insights.
    Analyzes calibration results, predictions, and feedback to produce evidence-based
    recommendations that tell marketers what to do differently.
    """

    def __init__(self, llm_client: LLMClient = None):
        """
        Initialize ActivationRecommender

        Args:
            llm_client: LLM client (optional, creates default if not provided)
        """
        self.llm = llm_client or LLMClient()
        logger.info("ActivationRecommender initialized")

    def generate_recommendations(self, simulation_id: str) -> List[Recommendation]:
        """
        Generate actionable campaign recommendations from calibration insights.

        Loads calibration results, predictions, and feedback, then uses LLM analysis
        to generate evidence-based recommendations covering messaging, targeting,
        channel, timing, creative, and budget dimensions.

        Args:
            simulation_id: Simulation ID

        Returns:
            List of Recommendation objects

        Raises:
            ValueError: If no calibration data exists for the simulation
        """
        logger.info(f"Generating recommendations for simulation_id={simulation_id}")

        # Load calibration results and summary
        calibration_results = CalibrationManager.get_results(simulation_id)
        summary = CalibrationManager.get_summary(simulation_id)

        if not calibration_results:
            raise ValueError(
                f"No calibration results found for simulation_id={simulation_id}. "
                "Run calibration before generating recommendations."
            )

        if not summary:
            raise ValueError(
                f"No calibration summary found for simulation_id={simulation_id}. "
                "Run calibration before generating recommendations."
            )

        # Load predictions and feedback for additional context
        predictions = PredictionManager.get_predictions(simulation_id)
        feedback_entries = FeedbackManager.get_feedback(simulation_id)

        logger.info(
            f"Loaded {len(calibration_results)} calibration results, "
            f"{len(predictions)} predictions, "
            f"{len(feedback_entries)} feedback entries"
        )

        # Generate recommendations via LLM
        raw_recommendations = self._generate_via_llm(
            calibration_results, predictions, feedback_entries, summary
        )
        logger.info(f"LLM returned {len(raw_recommendations)} raw recommendations")

        # Create Recommendation objects
        now = datetime.now().isoformat()
        recommendations = []

        for rec_data in raw_recommendations:
            recommendation_id = f"rec_{uuid.uuid4().hex[:12]}"

            # Parse recommendation type safely
            rec_type_str = str(rec_data.get('type', 'messaging')).strip().lower()
            if rec_type_str not in VALID_RECOMMENDATION_TYPES:
                rec_type_str = 'messaging'
            rec_type = RecommendationType(rec_type_str)

            # Clamp priority to 1-5
            priority = rec_data.get('priority', 3)
            try:
                priority = int(priority)
            except (TypeError, ValueError):
                priority = 3
            priority = max(1, min(5, priority))

            # Ensure target_segments is a list
            target_segments = rec_data.get('target_segments', [])
            if not isinstance(target_segments, list):
                target_segments = [str(target_segments)] if target_segments else []
            target_segments = [str(s).strip() for s in target_segments if s]

            recommendation = Recommendation(
                recommendation_id=recommendation_id,
                simulation_id=simulation_id,
                recommendation_type=rec_type,
                title=str(rec_data.get('title', '')).strip(),
                description=str(rec_data.get('description', '')).strip(),
                target_segments=target_segments,
                priority=priority,
                impact_estimate=str(rec_data.get('impact_estimate', '')).strip(),
                evidence=str(rec_data.get('evidence', '')).strip(),
                ethical_flags=[],  # Populated later by ethical guardrails service
                implementation_notes=str(rec_data.get('implementation_notes', '')).strip(),
                created_at=now,
            )
            recommendations.append(recommendation)

        # Sort by priority (1 = highest priority first)
        recommendations.sort(key=lambda r: r.priority)

        # Save via RecommendationManager
        RecommendationManager.save_recommendations(simulation_id, recommendations)
        logger.info(
            f"Saved {len(recommendations)} recommendations for simulation_id={simulation_id}"
        )

        return recommendations

    def _generate_via_llm(
        self,
        calibration_results: List[CalibrationResult],
        predictions: List[Prediction],
        feedback_entries: List[FeedbackEntry],
        summary: CalibrationSummary,
    ) -> List[Dict]:
        """
        Use LLM to generate actionable campaign recommendations.

        Builds a comprehensive prompt with all available calibration data and asks
        the LLM to produce 5-12 evidence-based recommendations.

        Args:
            calibration_results: List of CalibrationResult objects
            predictions: List of Prediction objects
            feedback_entries: List of FeedbackEntry objects
            summary: CalibrationSummary object

        Returns:
            List of recommendation dictionaries
        """
        messages = self._build_recommendation_prompt(
            calibration_results, predictions, feedback_entries, summary
        )

        try:
            result = self.llm.chat_json(
                messages=messages,
                temperature=0.5,
                max_tokens=4096,
            )
        except Exception as e:
            logger.error(f"LLM recommendation generation failed: {e}")
            return []

        # Extract and validate recommendations
        raw_recs = result.get('recommendations', [])
        if not isinstance(raw_recs, list):
            logger.warning(f"LLM 'recommendations' field is not a list: {type(raw_recs)}")
            return []

        validated = []
        for i, rec in enumerate(raw_recs):
            if not isinstance(rec, dict):
                logger.warning(f"Recommendation {i} is not a dict, skipping")
                continue

            if self._validate_recommendation(rec):
                validated.append(rec)
            else:
                logger.warning(f"Recommendation {i} failed validation, skipping")

        logger.info(f"Validated {len(validated)}/{len(raw_recs)} recommendations")
        return validated

    def _build_recommendation_prompt(
        self,
        calibration_results: List[CalibrationResult],
        predictions: List[Prediction],
        feedback_entries: List[FeedbackEntry],
        summary: CalibrationSummary,
    ) -> List[Dict[str, str]]:
        """
        Build the messages list for the LLM recommendation generation call.

        Constructs a comprehensive prompt with calibration results organized by segment,
        prediction accuracy gaps, real feedback data, and summary insights.

        Args:
            calibration_results: List of CalibrationResult objects
            predictions: List of Prediction objects
            feedback_entries: List of FeedbackEntry objects
            summary: CalibrationSummary object

        Returns:
            List of message dicts with role and content
        """
        system_message = (
            "You are an expert marketing strategist reviewing campaign simulation results "
            "against real-world performance data. Your role is to generate actionable, "
            "evidence-based recommendations that help marketers improve their campaigns.\n\n"
            "Focus on:\n"
            "- What the data actually shows (not assumptions)\n"
            "- Practical, implementable suggestions that a marketing team can act on immediately\n"
            "- Specific segments and channels where changes will have the most impact\n"
            "- Measurable expected impact based on the calibration data\n"
            "- Responsible, ethical marketing practices — never suggest manipulative tactics\n\n"
            "**Important: You must output valid JSON format data. Do not output anything else.**"
        )

        # Build calibration results section organized by segment
        prediction_lookup = {p.prediction_id: p for p in predictions}
        segment_results: Dict[str, List[str]] = {}

        for result in calibration_results:
            pred = prediction_lookup.get(result.prediction_id)
            segment = pred.segment if pred else "Unknown"
            dimension = pred.dimension if pred else "Unknown"
            claim = pred.claim if pred else "N/A"

            line = (
                f"  - Dimension: {dimension}, "
                f"Claim: {claim}, "
                f"Predicted: {result.predicted_value}, "
                f"Actual: {result.actual_value}, "
                f"Deviation: {result.deviation}, "
                f"Accuracy: {result.accuracy_score}, "
                f"Direction Match: {result.direction_match}"
            )
            if result.analysis:
                line += f"\n    Analysis: {result.analysis}"

            if segment not in segment_results:
                segment_results[segment] = []
            segment_results[segment].append(line)

        calibration_text_parts = []
        for segment, lines in segment_results.items():
            calibration_text_parts.append(f"### {segment}")
            calibration_text_parts.extend(lines)
        calibration_text = "\n".join(calibration_text_parts)

        # Build prediction gaps section (sorted by deviation, worst first)
        sorted_results = sorted(calibration_results, key=lambda r: r.deviation, reverse=True)
        gap_lines = []
        for result in sorted_results[:10]:  # Top 10 biggest gaps
            pred = prediction_lookup.get(result.prediction_id)
            segment = pred.segment if pred else "Unknown"
            dimension = pred.dimension if pred else "Unknown"
            gap_lines.append(
                f"- {segment} / {dimension}: "
                f"predicted {result.predicted_value}, actual {result.actual_value}, "
                f"deviation {result.deviation} "
                f"({'direction WRONG' if not result.direction_match else 'direction correct'})"
            )
        gaps_text = "\n".join(gap_lines) if gap_lines else "No significant gaps found."

        # Build feedback section
        feedback_lines = []
        for entry in feedback_entries:
            line = (
                f"- Segment: {entry.segment or 'Unspecified'}, "
                f"Dimension: {entry.dimension}, "
                f"Metric: {entry.metric_name}, "
                f"Value: {entry.actual_value}, "
                f"Direction: {entry.actual_direction}, "
                f"Source: {entry.source.value if hasattr(entry.source, 'value') else entry.source}"
            )
            if entry.description:
                line += f"\n  Description: {entry.description}"
            if entry.raw_text:
                line += f"\n  Verbatim: \"{entry.raw_text}\""
            feedback_lines.append(line)
        feedback_text = "\n".join(feedback_lines) if feedback_lines else "No feedback data available."

        # Build summary section
        summary_text = (
            f"- Overall Accuracy: {summary.overall_accuracy:.1%}\n"
            f"- Direction Accuracy: {summary.direction_accuracy:.1%}\n"
            f"- Calibrated: {summary.calibrated_predictions}/{summary.total_predictions} predictions\n"
            f"- Strongest Segments: {', '.join(summary.strongest_segments) if summary.strongest_segments else 'N/A'}\n"
            f"- Weakest Segments: {', '.join(summary.weakest_segments) if summary.weakest_segments else 'N/A'}\n"
            f"- Key Insights: {'; '.join(summary.key_insights) if summary.key_insights else 'N/A'}\n"
            f"- Improvement Suggestions: {'; '.join(summary.improvement_suggestions) if summary.improvement_suggestions else 'N/A'}"
        )

        user_message = (
            f"## Calibration Summary\n"
            f"{summary_text}\n\n"
            f"## Calibration Results by Segment\n"
            f"{calibration_text}\n\n"
            f"## Biggest Prediction Gaps (sorted by deviation)\n"
            f"{gaps_text}\n\n"
            f"## Real-World Feedback Data\n"
            f"{feedback_text}\n\n"
            f"---\n\n"
            f"Based on ALL the data above, generate 5-12 actionable campaign recommendations.\n\n"
            f"Cover these recommendation types where the data supports them:\n"
            f"- **messaging**: Which messages resonated, which flopped, what to say differently\n"
            f"- **targeting**: Which segments were over/under-served, who was missed\n"
            f"- **channel**: Where engagement was highest/lowest vs. predicted\n"
            f"- **timing**: When engagement peaked vs. expected, scheduling adjustments\n"
            f"- **creative**: What content types worked, what formats to use\n"
            f"- **budget**: Where to reallocate spend based on actual performance\n\n"
            f"For each recommendation, provide:\n"
            f"- \"type\": one of \"messaging\", \"targeting\", \"channel\", \"timing\", \"creative\", \"budget\"\n"
            f"- \"title\": short, actionable title (max 80 characters)\n"
            f"- \"description\": detailed description of what to change and why, citing specific data\n"
            f"- \"target_segments\": array of affected segment names from the data\n"
            f"- \"priority\": 1 (most urgent) to 5 (nice to have) — prioritize biggest impact gaps first\n"
            f"- \"impact_estimate\": expected measurable improvement (e.g., \"Expected 25-30% improvement in Gen Z engagement\")\n"
            f"- \"evidence\": specific calibration data that supports this recommendation (cite actual numbers)\n"
            f"- \"implementation_notes\": practical, step-by-step guidance for the marketing team\n\n"
            f"Output a JSON object with a \"recommendations\" array containing 5-12 recommendations.\n"
            f"Prioritize recommendations that address the biggest prediction gaps and weakest segments."
        )

        return [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message},
        ]

    def _validate_recommendation(self, rec: Dict) -> bool:
        """
        Validate a single recommendation dictionary from the LLM output.

        Checks that all required fields are present and have valid values.

        Args:
            rec: Recommendation dictionary

        Returns:
            True if the recommendation is valid, False otherwise
        """
        # Check required string fields
        required_str_fields = ['type', 'title', 'description', 'impact_estimate', 'evidence', 'implementation_notes']
        for field_name in required_str_fields:
            value = rec.get(field_name)
            if not value or not str(value).strip():
                logger.warning(f"Recommendation missing or empty field: {field_name}")
                return False

        # Validate type is a valid RecommendationType
        rec_type = str(rec.get('type', '')).strip().lower()
        if rec_type not in VALID_RECOMMENDATION_TYPES:
            logger.warning(f"Invalid recommendation type: {rec_type}")
            return False

        # Validate priority is 1-5
        priority = rec.get('priority')
        try:
            priority = int(priority)
        except (TypeError, ValueError):
            logger.warning(f"Invalid priority value: {rec.get('priority')}")
            return False

        if priority < 1 or priority > 5:
            logger.warning(f"Priority out of range (1-5): {priority}")
            return False

        # Validate target_segments is a list (can be empty)
        target_segments = rec.get('target_segments')
        if target_segments is not None and not isinstance(target_segments, list):
            logger.warning(f"target_segments is not a list: {type(target_segments)}")
            return False

        return True
