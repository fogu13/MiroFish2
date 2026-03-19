"""
Persona Refinement Service
Analyzes calibration results to generate specific adjustments to agent behavior parameters,
enabling the simulation to improve prediction accuracy over successive cycles.
"""

import json
import uuid
from collections import defaultdict
from datetime import datetime
from typing import Dict, Any, List

from ..utils.llm_client import LLMClient
from ..utils.logger import get_logger
from ..models.prediction import Prediction, PredictionManager
from ..models.calibration import CalibrationResult, CalibrationSummary, CalibrationManager
from ..models.refinement import (
    RefinementAdjustment,
    RefinementSet,
    RefinementStatus,
    RefinementManager,
)

logger = get_logger('mirofish.persona_refiner')


# Known adjustable parameters with their valid ranges and descriptions
ADJUSTABLE_PARAMETERS = {
    "activity_level": {
        "min": 0.0, "max": 1.0, "type": "float",
        "description": "Overall engagement level — higher means the agent posts and interacts more frequently"
    },
    "posts_per_hour": {
        "min": 0.0, "max": 3.0, "type": "float",
        "description": "How many posts per hour the agent creates — controls content generation rate"
    },
    "comments_per_hour": {
        "min": 0.0, "max": 5.0, "type": "float",
        "description": "How many comments per hour the agent creates — controls responsiveness to others"
    },
    "active_hours": {
        "min": 0, "max": 23, "type": "list_int",
        "description": "Hours (0-23) when the agent is active — determines when content appears in the simulation"
    },
    "response_delay_min": {
        "min": 1, "max": 120, "type": "int",
        "description": "Minimum response delay in minutes — lower means faster reactions to content"
    },
    "response_delay_max": {
        "min": 5, "max": 480, "type": "int",
        "description": "Maximum response delay in minutes — upper bound on how long before reacting"
    },
    "sentiment_bias": {
        "min": -1.0, "max": 1.0, "type": "float",
        "description": "Positive/negative sentiment tendency — affects tone of generated content (-1=negative, 0=neutral, 1=positive)"
    },
    "stance": {
        "valid_values": ["supportive", "opposing", "neutral", "observer"],
        "type": "enum",
        "description": "Overall attitude toward campaign topics — shapes whether agent content supports or opposes the campaign"
    },
    "influence_weight": {
        "min": 0.1, "max": 5.0, "type": "float",
        "description": "How much impact this agent's posts have on others — higher means more visibility and cascade effect"
    },
}

# Valid parameter names set for quick lookup
VALID_PARAMETER_NAMES = set(ADJUSTABLE_PARAMETERS.keys())

# Valid stances
VALID_STANCES = {"supportive", "opposing", "neutral", "observer"}


REFINEMENT_SYSTEM_PROMPT = """\
You are an expert persona calibration specialist for consumer behavior simulations. \
Your task is to analyze calibration results (comparing predicted vs actual consumer behavior) \
and recommend precise, data-driven adjustments to agent behavior parameters so that the \
next simulation run produces more accurate predictions.

**Important: You must output valid JSON format data. Do not output anything else.**

## Agent Behavior Parameters and Their Valid Ranges

Each simulated agent (representing a consumer segment or market entity) has the following \
adjustable parameters:

- **activity_level** (float, 0.0-1.0): Overall engagement level. Higher values produce \
more frequent interactions. Affects how visible this segment is in the simulation.
- **posts_per_hour** (float, 0.0-3.0): Content creation rate. Directly impacts how much \
original content this segment generates.
- **comments_per_hour** (float, 0.0-5.0): Comment/reply rate. Controls responsiveness \
to other agents' content.
- **active_hours** (list of ints, 0-23): Hours when the agent is active. Determines \
temporal distribution of content.
- **response_delay_min** (int, 1-120): Minimum response delay in minutes. Lower = \
more reactive.
- **response_delay_max** (int, 5-480): Maximum response delay in minutes. Upper bound \
on reaction time.
- **sentiment_bias** (float, -1.0 to 1.0): Tendency toward positive or negative sentiment. \
-1.0 = very negative, 0.0 = neutral, 1.0 = very positive.
- **stance** (enum: "supportive", "opposing", "neutral", "observer"): Overall attitude \
toward campaign topics.
- **influence_weight** (float, 0.1-5.0): How much impact this agent's posts have on others. \
Higher = more cascade/viral potential.

## Adjustment Principles

1. **Conservative**: Make small, incremental adjustments. Do not overcorrect — a deviation \
of 0.15 should produce an adjustment of roughly 0.05-0.10, not 0.15.
2. **Data-driven**: Every adjustment must be justified by specific calibration data \
(deviation, direction mismatch, accuracy score).
3. **Reversible**: Adjustments should be easily reversible in the next cycle if they \
overshoot. Prefer nudging over large swings.
4. **Targeted**: Only adjust parameters that are clearly related to the accuracy gap. \
Do not adjust parameters for segments that are already accurate (accuracy_score > 0.85).
5. **Proportional**: Larger deviations warrant slightly larger adjustments, but always \
keep adjustments under 50% of the observed deviation."""


REFINEMENT_USER_PROMPT_TEMPLATE = """\
## Calibration Results by Segment

{calibration_by_segment}

## Calibration Summary

- Overall Accuracy: {overall_accuracy:.1%}
- Direction Accuracy: {direction_accuracy:.1%}
- Strongest Segments: {strongest_segments}
- Weakest Segments: {weakest_segments}
- Key Insights: {key_insights}
- Improvement Suggestions: {improvement_suggestions}

## Current Default Parameter Values by Entity Type

{default_configs}

---

Based on the calibration data above, recommend specific parameter adjustments for agent \
entity types where predictions were inaccurate. Focus on the weakest segments first.

Output a JSON object with:
- "adjustments": An array of adjustment objects, each with:
  - "entity_type": The agent entity type to adjust (e.g., "YoungConsumer")
  - "parameter": The parameter name to adjust (must be one of: {valid_parameters})
  - "original_value": The current/default value as a string
  - "adjusted_value": The recommended new value as a string
  - "reason": A concise explanation of why this adjustment is needed, referencing specific calibration data
  - "confidence": A float 0.0-1.0 indicating confidence in this adjustment
- "summary": A 2-3 sentence summary of the key adjustments and their expected impact
- "expected_improvement": A float 0.0-1.0 estimating the overall accuracy improvement these adjustments should produce

Rules:
- Only include adjustments for parameters where calibration data clearly indicates a problem
- Keep adjustments conservative (small incremental changes)
- Each adjustment must reference specific deviation or accuracy data
- Do not adjust segments with accuracy_score > 0.85 unless direction_match is False
- Provide between 1 and 15 adjustments total
- expected_improvement should be realistic (typically 0.02-0.15)"""


class PersonaRefiner:
    """
    Persona Refinement Service
    Analyzes calibration results to generate specific adjustments to agent behavior
    parameters, enabling the simulation to improve prediction accuracy over successive cycles.
    """

    def __init__(self, llm_client: LLMClient = None):
        """
        Initialize PersonaRefiner

        Args:
            llm_client: LLM client (optional, creates default if not provided)
        """
        self.llm = llm_client or LLMClient()
        self._llm_summary = ""
        self._expected_improvement = 0.0
        logger.info("PersonaRefiner initialized")

    def generate_refinements(self, simulation_id: str) -> RefinementSet:
        """
        Generate refinement adjustments based on calibration results for a simulation.

        Loads calibration results and predictions, analyzes accuracy gaps per segment,
        uses LLM to recommend parameter adjustments, and saves the refinement set.

        Args:
            simulation_id: Simulation ID whose calibration data to analyze

        Returns:
            RefinementSet with all recommended adjustments

        Raises:
            ValueError: If no calibration data exists for the simulation
        """
        logger.info(f"Generating refinements for simulation_id={simulation_id}")

        # Load calibration results and summary
        calibration_results = CalibrationManager.get_results(simulation_id)
        calibration_summary = CalibrationManager.get_summary(simulation_id)

        if not calibration_results:
            raise ValueError(
                f"No calibration results found for simulation_id={simulation_id}. "
                "Run calibration before generating refinements."
            )

        if not calibration_summary:
            raise ValueError(
                f"No calibration summary found for simulation_id={simulation_id}. "
                "Run calibration before generating refinements."
            )

        # Load predictions
        predictions = PredictionManager.get_predictions(simulation_id)
        if not predictions:
            raise ValueError(
                f"No predictions found for simulation_id={simulation_id}. "
                "Predictions are required to map calibration results to segments."
            )

        # Build prediction lookup
        prediction_map: Dict[str, Prediction] = {
            p.prediction_id: p for p in predictions
        }

        # Group calibration results by segment
        results_by_segment: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for result in calibration_results:
            prediction = prediction_map.get(result.prediction_id)
            if prediction:
                results_by_segment[prediction.segment].append({
                    "calibration_id": result.calibration_id,
                    "prediction_id": result.prediction_id,
                    "segment": prediction.segment,
                    "dimension": prediction.dimension,
                    "predicted_value": result.predicted_value,
                    "actual_value": result.actual_value,
                    "deviation": result.deviation,
                    "accuracy_score": result.accuracy_score,
                    "direction_match": result.direction_match,
                    "analysis": result.analysis,
                    "recommendations": result.recommendations,
                })
            else:
                logger.warning(
                    f"Prediction {result.prediction_id} not found for calibration "
                    f"result {result.calibration_id}, skipping"
                )

        if not results_by_segment:
            raise ValueError(
                f"No calibration results could be mapped to predictions for "
                f"simulation_id={simulation_id}."
            )

        logger.info(
            f"Grouped calibration results into {len(results_by_segment)} segments: "
            f"{list(results_by_segment.keys())}"
        )

        # Generate adjustments via LLM
        raw_adjustments = self._generate_adjustments_via_llm(
            calibration_results=calibration_results,
            predictions=predictions,
            summary=calibration_summary,
            results_by_segment=results_by_segment,
        )

        # Create RefinementAdjustment objects
        now = datetime.now().isoformat()
        adjustments: List[RefinementAdjustment] = []

        for adj in raw_adjustments:
            adjustment_id = f"adj_{uuid.uuid4().hex[:12]}"

            # Find the most relevant calibration result for this adjustment
            entity_type = adj.get("entity_type", "")
            source_prediction_id = ""
            source_calibration_id = ""

            # Find the worst-performing calibration result for this entity type
            for segment, seg_results in results_by_segment.items():
                for sr in seg_results:
                    # Match by checking if entity_type appears in the segment name
                    # (segments are often named like the entity type)
                    if entity_type.lower() in segment.lower() or segment.lower() in entity_type.lower():
                        if not source_calibration_id or sr["accuracy_score"] < _get_score(
                            results_by_segment, source_prediction_id
                        ):
                            source_prediction_id = sr["prediction_id"]
                            source_calibration_id = sr["calibration_id"]

            # If no direct match, use the first calibration result from the weakest segment
            if not source_calibration_id and calibration_summary.weakest_segments:
                weakest = calibration_summary.weakest_segments[0]
                if weakest in results_by_segment and results_by_segment[weakest]:
                    first = results_by_segment[weakest][0]
                    source_prediction_id = first["prediction_id"]
                    source_calibration_id = first["calibration_id"]

            # Last resort: use the first calibration result
            if not source_calibration_id and calibration_results:
                source_prediction_id = calibration_results[0].prediction_id
                source_calibration_id = calibration_results[0].calibration_id

            adjustment = RefinementAdjustment(
                adjustment_id=adjustment_id,
                entity_type=entity_type,
                entity_name="",  # Applied at type level, not individual entity
                parameter=adj.get("parameter", ""),
                original_value=str(adj.get("original_value", "")),
                adjusted_value=str(adj.get("adjusted_value", "")),
                adjustment_reason=adj.get("reason", ""),
                confidence=self._clamp_float(adj.get("confidence", 0.5), 0.0, 1.0),
                source_prediction_id=source_prediction_id,
                source_calibration_id=source_calibration_id,
            )
            adjustments.append(adjustment)

            logger.info(
                f"Adjustment: {entity_type}.{adj.get('parameter', '')} "
                f"{adj.get('original_value', '')} -> {adj.get('adjusted_value', '')} "
                f"(confidence={adj.get('confidence', 0):.2f})"
            )

        # Count adjustments per segment/entity_type
        segment_adjustments: Dict[str, int] = defaultdict(int)
        for adj in adjustments:
            segment_adjustments[adj.entity_type] += 1

        # Build RefinementSet
        refinement_id = f"ref_{uuid.uuid4().hex[:12]}"
        refinement_set = RefinementSet(
            refinement_id=refinement_id,
            simulation_id=simulation_id,
            target_simulation_id=None,
            status=RefinementStatus.PENDING,
            total_adjustments=len(adjustments),
            adjustments=adjustments,
            summary=self._llm_summary,
            segment_adjustments=dict(segment_adjustments),
            accuracy_before=calibration_summary.overall_accuracy,
            expected_accuracy_improvement=self._clamp_float(
                self._expected_improvement, 0.0, 1.0
            ),
            created_at=now,
            updated_at=now,
        )

        # Save via RefinementManager
        RefinementManager.save_refinement(simulation_id, refinement_set)
        logger.info(
            f"Saved refinement set {refinement_id} for simulation_id={simulation_id}: "
            f"{len(adjustments)} adjustments, "
            f"accuracy_before={calibration_summary.overall_accuracy:.3f}, "
            f"expected_improvement={self._expected_improvement:.3f}"
        )

        return refinement_set

    def _generate_adjustments_via_llm(
        self,
        calibration_results: List[CalibrationResult],
        predictions: List[Prediction],
        summary: CalibrationSummary,
        results_by_segment: Dict[str, List[Dict[str, Any]]],
    ) -> List[Dict]:
        """
        Use LLM to generate specific parameter adjustment recommendations.

        Args:
            calibration_results: All calibration results
            predictions: All predictions for the simulation
            summary: Calibration summary with aggregate metrics
            results_by_segment: Calibration data grouped by segment

        Returns:
            List of validated adjustment dictionaries
        """
        messages = self._build_refinement_prompt(
            calibration_results=calibration_results,
            predictions=predictions,
            summary=summary,
            results_by_segment=results_by_segment,
        )

        # Store summary/improvement for use when building the RefinementSet
        self._llm_summary = ""
        self._expected_improvement = 0.0

        try:
            logger.info("Calling LLM for refinement adjustments...")
            result = self.llm.chat_json(
                messages=messages,
                temperature=0.3,
                max_tokens=4096,
            )
        except Exception as e:
            logger.error(f"LLM refinement generation failed: {e}")
            self._llm_summary = "Refinement generation failed due to LLM error."
            self._expected_improvement = 0.0
            return []

        # Extract and validate adjustments
        raw_adjustments = result.get("adjustments", [])
        if not isinstance(raw_adjustments, list):
            logger.warning(
                f"LLM 'adjustments' field is not a list: {type(raw_adjustments)}"
            )
            raw_adjustments = []

        # Extract summary and expected improvement
        self._llm_summary = str(result.get("summary", "")).strip()
        self._expected_improvement = self._clamp_float(
            result.get("expected_improvement", 0.0), 0.0, 1.0
        )

        # Validate each adjustment
        validated = []
        for i, adj in enumerate(raw_adjustments):
            if not isinstance(adj, dict):
                logger.warning(f"Adjustment {i} is not a dict, skipping")
                continue

            if self._validate_adjustment(adj):
                # Clamp the adjusted value to valid range
                adj = self._clamp_adjustment_value(adj)
                validated.append(adj)
            else:
                logger.warning(
                    f"Adjustment {i} failed validation: "
                    f"entity_type={adj.get('entity_type')}, "
                    f"parameter={adj.get('parameter')}"
                )

        logger.info(f"Validated {len(validated)}/{len(raw_adjustments)} adjustments")
        return validated

    def _build_refinement_prompt(
        self,
        calibration_results: List[CalibrationResult],
        predictions: List[Prediction],
        summary: CalibrationSummary,
        results_by_segment: Dict[str, List[Dict[str, Any]]],
    ) -> List[Dict[str, str]]:
        """
        Build the messages list for the LLM refinement call.

        Args:
            calibration_results: All calibration results
            predictions: All predictions
            summary: Calibration summary
            results_by_segment: Calibration data grouped by segment

        Returns:
            List of message dicts with role and content
        """
        # Build calibration data organized by segment
        segment_lines = []
        for segment, seg_results in results_by_segment.items():
            segment_lines.append(f"\n### Segment: {segment}")
            for sr in seg_results:
                segment_lines.append(
                    f"- Dimension: {sr['dimension']}, "
                    f"Predicted: {sr['predicted_value']}, "
                    f"Actual: {sr['actual_value']}, "
                    f"Deviation: {sr['deviation']}, "
                    f"Accuracy: {sr['accuracy_score']}, "
                    f"Direction Match: {sr['direction_match']}"
                )
                if sr.get('analysis'):
                    analysis_preview = sr['analysis'][:200]
                    segment_lines.append(f"  Analysis: {analysis_preview}")
        calibration_by_segment = "\n".join(segment_lines)

        # Build default config info by entity type (from simulation_config_generator rules)
        default_configs = self._get_default_config_descriptions()

        # Format summary fields
        strongest = ", ".join(summary.strongest_segments) if summary.strongest_segments else "None identified"
        weakest = ", ".join(summary.weakest_segments) if summary.weakest_segments else "None identified"
        insights = "\n  - ".join(summary.key_insights) if summary.key_insights else "None"
        suggestions = "\n  - ".join(summary.improvement_suggestions) if summary.improvement_suggestions else "None"

        valid_params = ", ".join(sorted(VALID_PARAMETER_NAMES))

        user_content = REFINEMENT_USER_PROMPT_TEMPLATE.format(
            calibration_by_segment=calibration_by_segment,
            overall_accuracy=summary.overall_accuracy,
            direction_accuracy=summary.direction_accuracy,
            strongest_segments=strongest,
            weakest_segments=weakest,
            key_insights=f"\n  - {insights}",
            improvement_suggestions=f"\n  - {suggestions}",
            default_configs=default_configs,
            valid_parameters=valid_params,
        )

        return [
            {"role": "system", "content": REFINEMENT_SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ]

    def _get_default_config_descriptions(self) -> str:
        """
        Build a description of default parameter values for each entity type.

        Returns:
            Formatted string describing default configs by entity type
        """
        defaults = {
            "CompetitorBrand / Company / RetailChannel": {
                "activity_level": 0.2, "posts_per_hour": 0.1,
                "comments_per_hour": 0.05, "active_hours": "9-17",
                "response_delay_min": 60, "response_delay_max": 240,
                "sentiment_bias": 0.0, "stance": "neutral",
                "influence_weight": 3.0,
            },
            "Influencer": {
                "activity_level": 0.6, "posts_per_hour": 0.5,
                "comments_per_hour": 0.8, "active_hours": "10-13, 17-23",
                "response_delay_min": 5, "response_delay_max": 30,
                "sentiment_bias": 0.0, "stance": "neutral",
                "influence_weight": 2.5,
            },
            "IndustryPress / MediaOutlet": {
                "activity_level": 0.5, "posts_per_hour": 0.8,
                "comments_per_hour": 0.3, "active_hours": "7-23",
                "response_delay_min": 5, "response_delay_max": 30,
                "sentiment_bias": 0.0, "stance": "observer",
                "influence_weight": 2.0,
            },
            "IndustryAnalyst": {
                "activity_level": 0.4, "posts_per_hour": 0.3,
                "comments_per_hour": 0.5, "active_hours": "8-21",
                "response_delay_min": 15, "response_delay_max": 90,
                "sentiment_bias": 0.0, "stance": "neutral",
                "influence_weight": 2.0,
            },
            "YoungConsumer / EarlyAdopter": {
                "activity_level": 0.8, "posts_per_hour": 0.6,
                "comments_per_hour": 1.5, "active_hours": "8-13, 18-23",
                "response_delay_min": 1, "response_delay_max": 15,
                "sentiment_bias": 0.0, "stance": "neutral",
                "influence_weight": 0.8,
            },
            "PriceSensitiveShopper / ParentConsumer": {
                "activity_level": 0.4, "posts_per_hour": 0.3,
                "comments_per_hour": 0.6, "active_hours": "12-13, 19-22",
                "response_delay_min": 10, "response_delay_max": 30,
                "sentiment_bias": 0.0, "stance": "neutral",
                "influence_weight": 0.6,
            },
            "BrandLoyalist": {
                "activity_level": 0.5, "posts_per_hour": 0.4,
                "comments_per_hour": 0.8, "active_hours": "9-13, 18-22",
                "response_delay_min": 5, "response_delay_max": 30,
                "sentiment_bias": 0.2, "stance": "supportive",
                "influence_weight": 1.0,
            },
            "PremiumBuyer": {
                "activity_level": 0.3, "posts_per_hour": 0.2,
                "comments_per_hour": 0.4, "active_hours": "10-12, 19-22",
                "response_delay_min": 15, "response_delay_max": 60,
                "sentiment_bias": 0.0, "stance": "neutral",
                "influence_weight": 1.2,
            },
            "MarketingAgency": {
                "activity_level": 0.4, "posts_per_hour": 0.3,
                "comments_per_hour": 0.2, "active_hours": "9-17",
                "response_delay_min": 30, "response_delay_max": 120,
                "sentiment_bias": 0.0, "stance": "observer",
                "influence_weight": 1.5,
            },
        }

        lines = []
        for entity_type, params in defaults.items():
            lines.append(f"\n### {entity_type}")
            for param, value in params.items():
                lines.append(f"  - {param}: {value}")

        return "\n".join(lines)

    def _validate_adjustment(self, adj: Dict) -> bool:
        """
        Validate that an adjustment dictionary has required fields with valid values.

        Args:
            adj: Adjustment dictionary from LLM

        Returns:
            True if valid, False otherwise
        """
        # Check required fields exist
        required_fields = ["entity_type", "parameter", "original_value", "adjusted_value"]
        for field_name in required_fields:
            if not adj.get(field_name) and adj.get(field_name) != 0:
                logger.warning(f"Adjustment missing required field: {field_name}")
                return False

        # Validate parameter is known
        parameter = str(adj.get("parameter", "")).strip()
        if parameter not in VALID_PARAMETER_NAMES:
            logger.warning(f"Unknown parameter: {parameter}")
            return False

        # Validate adjusted_value is parseable
        adjusted_value = str(adj.get("adjusted_value", "")).strip()
        param_spec = ADJUSTABLE_PARAMETERS[parameter]

        if param_spec["type"] == "float":
            try:
                float(adjusted_value)
            except (ValueError, TypeError):
                logger.warning(
                    f"Cannot parse adjusted_value '{adjusted_value}' as float "
                    f"for parameter '{parameter}'"
                )
                return False

        elif param_spec["type"] == "int":
            try:
                int(float(adjusted_value))
            except (ValueError, TypeError):
                logger.warning(
                    f"Cannot parse adjusted_value '{adjusted_value}' as int "
                    f"for parameter '{parameter}'"
                )
                return False

        elif param_spec["type"] == "enum":
            if adjusted_value not in param_spec["valid_values"]:
                logger.warning(
                    f"Invalid enum value '{adjusted_value}' for parameter '{parameter}'. "
                    f"Valid: {param_spec['valid_values']}"
                )
                return False

        elif param_spec["type"] == "list_int":
            # Accept JSON array string or comma-separated
            try:
                parsed = json.loads(adjusted_value)
                if not isinstance(parsed, list):
                    logger.warning(
                        f"adjusted_value for '{parameter}' is not a list: {adjusted_value}"
                    )
                    return False
                for item in parsed:
                    if not isinstance(item, (int, float)) or int(item) < 0 or int(item) > 23:
                        logger.warning(
                            f"Invalid hour value {item} in active_hours adjustment"
                        )
                        return False
            except (json.JSONDecodeError, TypeError):
                logger.warning(
                    f"Cannot parse adjusted_value '{adjusted_value}' as list for "
                    f"parameter '{parameter}'"
                )
                return False

        return True

    def _clamp_adjustment_value(self, adj: Dict) -> Dict:
        """
        Clamp an adjustment's adjusted_value to valid ranges.

        Args:
            adj: Validated adjustment dictionary

        Returns:
            Adjustment dictionary with clamped values
        """
        parameter = str(adj["parameter"]).strip()
        adjusted_value = str(adj["adjusted_value"]).strip()
        param_spec = ADJUSTABLE_PARAMETERS[parameter]

        if param_spec["type"] == "float":
            val = float(adjusted_value)
            clamped = max(param_spec["min"], min(param_spec["max"], val))
            if clamped != val:
                logger.info(
                    f"Clamped {parameter}: {val} -> {clamped} "
                    f"(range: {param_spec['min']}-{param_spec['max']})"
                )
            adj["adjusted_value"] = str(round(clamped, 4))

        elif param_spec["type"] == "int":
            val = int(float(adjusted_value))
            clamped = max(param_spec["min"], min(param_spec["max"], val))
            if clamped != val:
                logger.info(
                    f"Clamped {parameter}: {val} -> {clamped} "
                    f"(range: {param_spec['min']}-{param_spec['max']})"
                )
            adj["adjusted_value"] = str(clamped)

        elif param_spec["type"] == "list_int":
            parsed = json.loads(adjusted_value)
            clamped = sorted(set(
                max(0, min(23, int(h))) for h in parsed
            ))
            adj["adjusted_value"] = json.dumps(clamped)

        # enum type needs no clamping (already validated)

        return adj

    def apply_refinements_to_config(
        self, refinement: RefinementSet, simulation_config: Dict
    ) -> Dict:
        """
        Apply refinement adjustments to an existing simulation config.

        Takes a simulation configuration dictionary and applies all adjustments
        from the refinement set, modifying matching agent configs by entity_type.

        Args:
            refinement: RefinementSet with adjustments to apply
            simulation_config: Existing simulation config dictionary
                (as returned by SimulationParameters.to_dict())

        Returns:
            Modified simulation config dictionary with adjustments applied
        """
        logger.info(
            f"Applying {refinement.total_adjustments} refinements to simulation config"
        )

        agent_configs = simulation_config.get("agent_configs", [])
        if not agent_configs:
            logger.warning("No agent_configs found in simulation config, nothing to apply")
            return simulation_config

        applied_count = 0

        for adjustment in refinement.adjustments:
            entity_type = adjustment.entity_type.lower()
            parameter = adjustment.parameter
            adjusted_value = adjustment.adjusted_value

            # Find matching agent configs by entity_type
            for agent_config in agent_configs:
                agent_entity_type = agent_config.get("entity_type", "").lower()
                if agent_entity_type != entity_type:
                    continue

                # Parse and apply the adjusted value
                param_spec = ADJUSTABLE_PARAMETERS.get(parameter)
                if not param_spec:
                    logger.warning(f"Unknown parameter '{parameter}', skipping")
                    continue

                old_value = agent_config.get(parameter)

                try:
                    if param_spec["type"] == "float":
                        agent_config[parameter] = float(adjusted_value)
                    elif param_spec["type"] == "int":
                        agent_config[parameter] = int(float(adjusted_value))
                    elif param_spec["type"] == "enum":
                        agent_config[parameter] = adjusted_value
                    elif param_spec["type"] == "list_int":
                        agent_config[parameter] = json.loads(adjusted_value)

                    logger.info(
                        f"Applied: {agent_config.get('entity_name', agent_entity_type)}"
                        f".{parameter} = {old_value} -> {agent_config[parameter]}"
                    )
                    applied_count += 1

                except (ValueError, TypeError, json.JSONDecodeError) as e:
                    logger.error(
                        f"Failed to apply adjustment {adjustment.adjustment_id} "
                        f"to {agent_entity_type}.{parameter}: {e}"
                    )

        simulation_config["agent_configs"] = agent_configs

        logger.info(
            f"Applied {applied_count} parameter changes across agent configs"
        )

        return simulation_config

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


def _get_score(
    results_by_segment: Dict[str, List[Dict[str, Any]]],
    prediction_id: str,
) -> float:
    """
    Look up the accuracy score for a prediction_id in the results_by_segment map.

    Args:
        results_by_segment: Calibration data grouped by segment
        prediction_id: Prediction ID to look up

    Returns:
        Accuracy score, or 1.0 if not found
    """
    for seg_results in results_by_segment.values():
        for sr in seg_results:
            if sr["prediction_id"] == prediction_id:
                return sr["accuracy_score"]
    return 1.0
