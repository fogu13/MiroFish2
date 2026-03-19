"""
Feedback Mapper Service
Maps real-world feedback to simulation predictions using LLM-powered semantic matching.
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime

from ..models.feedback import FeedbackEntry, FeedbackManager
from ..models.prediction import Prediction, PredictionStatus, PredictionManager
from ..utils.llm_client import LLMClient
from ..utils.logger import get_logger

logger = get_logger('mirofish.feedback_mapper')


# System prompt for the mapping task
MAPPING_SYSTEM_PROMPT = """You are a marketing analytics expert. Your task is to match real-world campaign feedback entries to simulation predictions.

For each feedback entry, identify the 0-3 most relevant predictions based on:

1. **Segment similarity**: Does the feedback's consumer segment match or overlap with the prediction's target segment? Consider that segment names may differ slightly (e.g., "young adults" vs "YoungConsumer").
2. **Dimension alignment**: Does the feedback measure the same dimension (sentiment, engagement, conversion, awareness, brand_perception, purchase_intent) as the prediction?
3. **Claim relevance**: Does the feedback's description or metric relate to what the prediction claimed would happen?

Rules:
- Each feedback entry can match 0-3 predictions
- Only match if there is genuine relevance — do not force matches
- If a feedback entry has no relevant prediction, return an empty prediction_ids list
- Consider semantic similarity, not just exact string matching

You MUST output valid JSON in this exact format:
{"mappings": [{"feedback_id": "fb_xxx", "prediction_ids": ["pred_xxx", "pred_yyy"]}]}
"""


class FeedbackMapper:
    """
    Feedback Mapper
    Maps real-world feedback entries to simulation predictions using LLM-powered
    semantic matching.
    """

    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm_client = llm_client or LLMClient()
        self.logger = logger

    def map_feedback_to_predictions(self, simulation_id: str) -> Dict:
        """
        Map all feedback entries to predictions for a given simulation.

        Loads feedback and predictions, uses LLM to match them, and updates
        the stored entries with mapping information.

        Args:
            simulation_id: Simulation ID

        Returns:
            Mapping summary dict with total_feedback, total_predictions,
            mapped_count, unmapped_count, and mappings list
        """
        self.logger.info(
            "Starting feedback-to-prediction mapping for simulation %s",
            simulation_id
        )

        # Load feedback and predictions
        feedback_entries = FeedbackManager.get_feedback(simulation_id)
        predictions = PredictionManager.get_predictions(simulation_id)

        if not feedback_entries:
            self.logger.info("No feedback entries found for simulation %s", simulation_id)
            return {
                "total_feedback": 0,
                "total_predictions": len(predictions),
                "mapped_count": 0,
                "unmapped_count": 0,
                "mappings": [],
                "message": "No feedback entries to map"
            }

        if not predictions:
            self.logger.info("No predictions found for simulation %s", simulation_id)
            return {
                "total_feedback": len(feedback_entries),
                "total_predictions": 0,
                "mapped_count": 0,
                "unmapped_count": len(feedback_entries),
                "mappings": [],
                "message": "No predictions available to map against"
            }

        self.logger.info(
            "Mapping %d feedback entries to %d predictions",
            len(feedback_entries), len(predictions)
        )

        # Use LLM to perform the matching
        mappings = self._match_via_llm(feedback_entries, predictions)

        # Build a set of valid prediction IDs for validation
        valid_prediction_ids = {p.prediction_id for p in predictions}

        # Apply mappings to feedback entries and track results
        mapped_count = 0
        unmapped_count = 0
        matched_prediction_ids = set()

        for mapping in mappings:
            feedback_id = mapping.get("feedback_id", "")
            prediction_ids = mapping.get("prediction_ids", [])

            # Validate prediction IDs
            valid_ids = [pid for pid in prediction_ids if pid in valid_prediction_ids]

            if valid_ids:
                mapped_count += 1
                matched_prediction_ids.update(valid_ids)

                # Update the feedback entry with mapped prediction IDs
                FeedbackManager.update_feedback_entry(
                    simulation_id,
                    feedback_id,
                    {"mapped_prediction_ids": valid_ids}
                )
            else:
                unmapped_count += 1

        # Update prediction statuses to awaiting_feedback for matched predictions
        for prediction_id in matched_prediction_ids:
            PredictionManager.update_prediction_status(
                simulation_id,
                prediction_id,
                PredictionStatus.AWAITING_FEEDBACK
            )

        self.logger.info(
            "Mapping complete: %d mapped, %d unmapped, %d predictions matched",
            mapped_count, unmapped_count, len(matched_prediction_ids)
        )

        return {
            "total_feedback": len(feedback_entries),
            "total_predictions": len(predictions),
            "mapped_count": mapped_count,
            "unmapped_count": unmapped_count,
            "mappings": mappings
        }

    def _match_via_llm(
        self,
        feedback_entries: List[FeedbackEntry],
        predictions: List[Prediction]
    ) -> List[Dict]:
        """
        Use the LLM to match feedback entries to predictions.

        Args:
            feedback_entries: List of FeedbackEntry objects
            predictions: List of Prediction objects

        Returns:
            List of dicts: [{"feedback_id": "...", "prediction_ids": ["..."]}]
        """
        messages = self._build_mapping_prompt(feedback_entries, predictions)

        self.logger.info("Sending mapping request to LLM")

        try:
            result = self.llm_client.chat_json(
                messages=messages,
                temperature=0.2,
                max_tokens=4096
            )

            mappings = result.get("mappings", [])

            self.logger.info("LLM returned %d mappings", len(mappings))

            # Validate structure
            validated = []
            for mapping in mappings:
                if isinstance(mapping, dict) and "feedback_id" in mapping:
                    prediction_ids = mapping.get("prediction_ids", [])
                    if not isinstance(prediction_ids, list):
                        prediction_ids = []
                    validated.append({
                        "feedback_id": mapping["feedback_id"],
                        "prediction_ids": prediction_ids
                    })

            return validated

        except Exception as e:
            self.logger.error("LLM matching failed: %s", str(e))
            # Return empty mappings for all feedback entries on failure
            return [
                {"feedback_id": fb.feedback_id, "prediction_ids": []}
                for fb in feedback_entries
            ]

    def _build_mapping_prompt(
        self,
        feedback_entries: List[FeedbackEntry],
        predictions: List[Prediction]
    ) -> List[Dict[str, str]]:
        """
        Build the system + user messages for the LLM mapping task.

        Args:
            feedback_entries: List of FeedbackEntry objects
            predictions: List of Prediction objects

        Returns:
            List of message dicts for the LLM
        """
        # Format predictions
        pred_lines = []
        for p in predictions:
            pred_lines.append(
                f"- ID: {p.prediction_id} | Segment: {p.segment} | "
                f"Dimension: {p.dimension} | Claim: {p.claim}"
            )
        predictions_text = "\n".join(pred_lines)

        # Format feedback entries
        fb_lines = []
        for fb in feedback_entries:
            parts = [f"- ID: {fb.feedback_id}"]
            if fb.segment:
                parts.append(f"Segment: {fb.segment}")
            if fb.dimension:
                parts.append(f"Dimension: {fb.dimension}")
            if fb.metric_name:
                parts.append(f"Metric: {fb.metric_name}")
            if fb.description:
                parts.append(f"Description: {fb.description}")
            fb_lines.append(" | ".join(parts))
        feedback_text = "\n".join(fb_lines)

        user_message = f"""## Predictions

{predictions_text}

## Feedback Entries

{feedback_text}

Match each feedback entry to the 0-3 most relevant predictions. Return JSON:
{{"mappings": [{{"feedback_id": "...", "prediction_ids": ["..."]}}]}}"""

        return [
            {"role": "system", "content": MAPPING_SYSTEM_PROMPT},
            {"role": "user", "content": user_message}
        ]
