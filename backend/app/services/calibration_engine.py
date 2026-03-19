"""
Calibration Engine Service
Compares simulation predictions against real-world feedback to measure prediction accuracy
and generate insights for improving future simulations.
"""

import uuid
from collections import Counter
from datetime import datetime
from typing import Dict, Any, List

from ..utils.llm_client import LLMClient
from ..utils.logger import get_logger
from ..models.prediction import Prediction, PredictionStatus, PredictionManager
from ..models.feedback import FeedbackEntry, FeedbackManager
from ..models.calibration import (
    CalibrationResult,
    CalibrationSummary,
    CalibrationManager,
)

logger = get_logger('mirofish.calibration_engine')


class CalibrationEngine:
    """
    Calibration Engine
    Compares simulation predictions against real-world feedback to measure prediction accuracy
    and generate insights for improving future simulations.
    """

    def __init__(self, llm_client: LLMClient = None):
        """
        Initialize CalibrationEngine

        Args:
            llm_client: LLM client (optional, creates default if not provided)
        """
        self.llm = llm_client or LLMClient()
        logger.info("CalibrationEngine initialized")

    def run_calibration(self, simulation_id: str) -> Dict[str, Any]:
        """
        Run calibration for a simulation by comparing predictions against feedback.

        Loads predictions and feedback, calculates accuracy for each matched pair,
        generates LLM analysis, saves results, and produces a summary.

        Args:
            simulation_id: Simulation ID

        Returns:
            Summary dictionary with calibration results

        Raises:
            ValueError: If no predictions or feedback exist for the simulation
        """
        logger.info(f"Starting calibration for simulation_id={simulation_id}")

        # Load predictions and feedback
        predictions = PredictionManager.get_predictions(simulation_id)
        feedback_entries = FeedbackManager.get_feedback(simulation_id)

        if not predictions:
            raise ValueError(
                f"No predictions found for simulation_id={simulation_id}. "
                "Extract predictions before running calibration."
            )

        if not feedback_entries:
            raise ValueError(
                f"No feedback found for simulation_id={simulation_id}. "
                "Submit feedback before running calibration."
            )

        logger.info(
            f"Loaded {len(predictions)} predictions and "
            f"{len(feedback_entries)} feedback entries"
        )

        # Build a lookup: prediction_id -> list of feedback entries that map to it
        prediction_feedback_map: Dict[str, List[FeedbackEntry]] = {}
        for entry in feedback_entries:
            for pred_id in entry.mapped_prediction_ids:
                if pred_id not in prediction_feedback_map:
                    prediction_feedback_map[pred_id] = []
                prediction_feedback_map[pred_id].append(entry)

        # Calculate accuracy and generate analysis for each matched prediction
        results: List[CalibrationResult] = []
        now = datetime.now().isoformat()

        for prediction in predictions:
            matched_feedback = prediction_feedback_map.get(prediction.prediction_id)
            if not matched_feedback:
                logger.info(
                    f"Prediction {prediction.prediction_id} has no mapped feedback, skipping"
                )
                continue

            # Calculate accuracy metrics
            accuracy = self._calculate_accuracy(prediction, matched_feedback)

            # Generate LLM analysis
            analysis = self._generate_analysis(prediction, matched_feedback, accuracy)

            # Build CalibrationResult
            calibration_id = f"cal_{uuid.uuid4().hex[:12]}"
            result = CalibrationResult(
                calibration_id=calibration_id,
                simulation_id=simulation_id,
                prediction_id=prediction.prediction_id,
                feedback_ids=[e.feedback_id for e in matched_feedback],
                predicted_value=accuracy['predicted_value'],
                actual_value=accuracy['actual_value'],
                deviation=accuracy['deviation'],
                accuracy_score=accuracy['accuracy_score'],
                direction_match=accuracy['direction_match'],
                analysis=analysis.get('analysis', ''),
                recommendations=analysis.get('recommendations', []),
                created_at=now,
            )
            results.append(result)

        if not results:
            raise ValueError(
                f"No predictions could be matched to feedback for simulation_id={simulation_id}. "
                "Ensure feedback entries have mapped_prediction_ids set."
            )

        logger.info(f"Generated {len(results)} calibration results")

        # Save calibration results
        CalibrationManager.save_results(simulation_id, results)
        logger.info(f"Saved calibration results for simulation_id={simulation_id}")

        # Generate and save summary
        summary = self._generate_summary(simulation_id, results, len(predictions))
        CalibrationManager.save_summary(simulation_id, summary)
        logger.info(f"Saved calibration summary for simulation_id={simulation_id}")

        # Update prediction statuses to calibrated
        for result in results:
            PredictionManager.update_prediction_status(
                simulation_id, result.prediction_id, PredictionStatus.CALIBRATED
            )

        logger.info(
            f"Calibration complete for simulation_id={simulation_id}: "
            f"{len(results)}/{len(predictions)} predictions calibrated, "
            f"overall_accuracy={summary.overall_accuracy:.3f}"
        )

        return summary.to_dict()

    def _calculate_accuracy(
        self, prediction: Prediction, matched_feedback: List[FeedbackEntry]
    ) -> Dict[str, Any]:
        """
        Calculate accuracy metrics for a prediction against its matched feedback.

        Args:
            prediction: The prediction to evaluate
            matched_feedback: List of feedback entries matched to this prediction

        Returns:
            Dict with predicted_value, actual_value, deviation, accuracy_score, direction_match
        """
        # Average actual values from matched feedback
        actual_values = [entry.actual_value for entry in matched_feedback]
        avg_actual_value = sum(actual_values) / len(actual_values)

        # Calculate deviation and accuracy
        deviation = abs(prediction.predicted_value - avg_actual_value)
        accuracy_score = max(0.0, 1.0 - deviation)

        # Determine most common actual direction
        direction_counts = Counter(entry.actual_direction for entry in matched_feedback)
        most_common_direction = direction_counts.most_common(1)[0][0]
        direction_match = prediction.predicted_direction == most_common_direction

        return {
            'predicted_value': prediction.predicted_value,
            'actual_value': round(avg_actual_value, 4),
            'deviation': round(deviation, 4),
            'accuracy_score': round(accuracy_score, 4),
            'direction_match': direction_match,
        }

    def _generate_analysis(
        self,
        prediction: Prediction,
        feedback_entries: List[FeedbackEntry],
        accuracy: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Use LLM to analyze why a prediction was right or wrong.

        Args:
            prediction: The prediction being evaluated
            feedback_entries: Matched feedback entries
            accuracy: Calculated accuracy metrics

        Returns:
            Dict with 'analysis' (str) and 'recommendations' (List[str])
        """
        messages = self._build_analysis_prompt(prediction, feedback_entries, accuracy)

        try:
            result = self.llm.chat_json(
                messages=messages,
                temperature=0.4,
                max_tokens=1024,
            )
        except Exception as e:
            logger.error(
                f"LLM analysis failed for prediction {prediction.prediction_id}: {e}"
            )
            return {
                'analysis': 'Analysis could not be generated due to an LLM error.',
                'recommendations': [],
            }

        analysis = str(result.get('analysis', '')).strip()
        recommendations = result.get('recommendations', [])

        # Ensure recommendations is a list of strings
        if not isinstance(recommendations, list):
            recommendations = []
        recommendations = [str(r).strip() for r in recommendations if r]

        return {
            'analysis': analysis,
            'recommendations': recommendations,
        }

    def _generate_summary(
        self,
        simulation_id: str,
        results: List[CalibrationResult],
        total_predictions: int,
    ) -> CalibrationSummary:
        """
        Generate a calibration summary with aggregate metrics and LLM insights.

        Args:
            simulation_id: Simulation ID
            results: List of CalibrationResult objects
            total_predictions: Total number of predictions (including uncalibrated)

        Returns:
            CalibrationSummary object
        """
        # Calculate aggregate metrics
        accuracy_scores = [r.accuracy_score for r in results]
        overall_accuracy = sum(accuracy_scores) / len(accuracy_scores)

        direction_matches = [r.direction_match for r in results]
        direction_accuracy = sum(1 for m in direction_matches if m) / len(direction_matches)

        # Group by segment to find strongest/weakest
        segment_accuracies: Dict[str, List[float]] = {}
        for result in results:
            # Look up the prediction to get its segment
            prediction = PredictionManager.get_prediction(simulation_id, result.prediction_id)
            if prediction:
                segment = prediction.segment
                if segment not in segment_accuracies:
                    segment_accuracies[segment] = []
                segment_accuracies[segment].append(result.accuracy_score)

        # Calculate mean accuracy per segment
        segment_means: Dict[str, float] = {}
        for segment, scores in segment_accuracies.items():
            segment_means[segment] = sum(scores) / len(scores)

        # Sort segments by accuracy
        sorted_segments = sorted(segment_means.items(), key=lambda x: x[1], reverse=True)
        strongest_segments = [s[0] for s in sorted_segments[:3]]
        weakest_segments = [s[0] for s in sorted_segments[-3:] if s[1] < overall_accuracy]

        # Use LLM to generate insights and suggestions
        messages = self._build_summary_prompt(results, simulation_id)
        key_insights = []
        improvement_suggestions = []

        try:
            llm_result = self.llm.chat_json(
                messages=messages,
                temperature=0.4,
                max_tokens=2048,
            )
            raw_insights = llm_result.get('key_insights', [])
            raw_suggestions = llm_result.get('improvement_suggestions', [])

            if isinstance(raw_insights, list):
                key_insights = [str(i).strip() for i in raw_insights if i]
            if isinstance(raw_suggestions, list):
                improvement_suggestions = [str(s).strip() for s in raw_suggestions if s]

        except Exception as e:
            logger.error(f"LLM summary generation failed: {e}")
            key_insights = [
                f"Calibrated {len(results)} out of {total_predictions} predictions.",
                f"Overall accuracy: {overall_accuracy:.1%}.",
                f"Direction accuracy: {direction_accuracy:.1%}.",
            ]
            improvement_suggestions = [
                "Collect more feedback data for unmapped predictions.",
                "Review predictions with the lowest accuracy scores.",
            ]

        # Build summary
        summary_id = f"calsum_{uuid.uuid4().hex[:12]}"
        summary = CalibrationSummary(
            summary_id=summary_id,
            simulation_id=simulation_id,
            total_predictions=total_predictions,
            calibrated_predictions=len(results),
            overall_accuracy=round(overall_accuracy, 4),
            direction_accuracy=round(direction_accuracy, 4),
            strongest_segments=strongest_segments,
            weakest_segments=weakest_segments,
            key_insights=key_insights,
            improvement_suggestions=improvement_suggestions,
            created_at=datetime.now().isoformat(),
        )

        return summary

    def _build_analysis_prompt(
        self,
        prediction: Prediction,
        feedback_entries: List[FeedbackEntry],
        accuracy: Dict[str, Any],
    ) -> List[Dict[str, str]]:
        """
        Build the messages list for the LLM analysis call.

        Args:
            prediction: The prediction being evaluated
            feedback_entries: Matched feedback entries
            accuracy: Calculated accuracy metrics

        Returns:
            List of message dicts with role and content
        """
        # Format feedback entries for the prompt
        feedback_lines = []
        for entry in feedback_entries:
            feedback_lines.append(
                f"- Source: {entry.source.value if hasattr(entry.source, 'value') else entry.source}, "
                f"Metric: {entry.metric_name}, "
                f"Actual Value: {entry.actual_value}, "
                f"Direction: {entry.actual_direction}, "
                f"Description: {entry.description}"
            )
        feedback_text = "\n".join(feedback_lines)

        system_message = (
            "You are an expert marketing analyst comparing predicted and actual campaign results. "
            "Your task is to analyze why a simulation prediction was accurate or inaccurate, "
            "and provide actionable recommendations for improving future simulations.\n\n"
            "**Important: You must output valid JSON format data. Do not output anything else.**"
        )

        user_message = (
            f"## Prediction\n"
            f"- Segment: {prediction.segment}\n"
            f"- Dimension: {prediction.dimension}\n"
            f"- Claim: {prediction.claim}\n"
            f"- Predicted Value: {prediction.predicted_value}\n"
            f"- Predicted Direction: {prediction.predicted_direction}\n"
            f"- Confidence: {prediction.confidence}\n"
            f"- Evidence: {prediction.evidence}\n\n"
            f"## Feedback Data\n"
            f"{feedback_text}\n\n"
            f"## Accuracy Metrics\n"
            f"- Predicted Value: {accuracy['predicted_value']}\n"
            f"- Actual Value (avg): {accuracy['actual_value']}\n"
            f"- Deviation: {accuracy['deviation']}\n"
            f"- Accuracy Score: {accuracy['accuracy_score']}\n"
            f"- Direction Match: {accuracy['direction_match']}\n\n"
            f"---\n\n"
            f"Analyze why this prediction was accurate or inaccurate. "
            f"Consider what factors may have caused the deviation.\n\n"
            f"Output a JSON object with:\n"
            f'- "analysis": A concise 2-3 sentence analysis explaining why the prediction '
            f"was right or wrong\n"
            f'- "recommendations": An array of 1-3 specific, actionable recommendations '
            f"for improving this type of prediction in future simulations"
        )

        return [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message},
        ]

    def _build_summary_prompt(
        self,
        results: List[CalibrationResult],
        simulation_id: str,
    ) -> List[Dict[str, str]]:
        """
        Build the messages list for the LLM summary call.

        Args:
            results: List of CalibrationResult objects
            simulation_id: Simulation ID (for context)

        Returns:
            List of message dicts with role and content
        """
        # Build a table of results for the prompt
        result_lines = []
        for result in results:
            # Look up prediction for segment/dimension info
            prediction = PredictionManager.get_prediction(
                simulation_id, result.prediction_id
            )
            segment = prediction.segment if prediction else "Unknown"
            dimension = prediction.dimension if prediction else "Unknown"

            result_lines.append(
                f"- Segment: {segment}, Dimension: {dimension}, "
                f"Predicted: {result.predicted_value}, Actual: {result.actual_value}, "
                f"Accuracy: {result.accuracy_score}, Direction Match: {result.direction_match}"
            )
        results_text = "\n".join(result_lines)

        # Calculate quick stats for the prompt
        avg_accuracy = sum(r.accuracy_score for r in results) / len(results)
        direction_pct = sum(1 for r in results if r.direction_match) / len(results)

        system_message = (
            "You are a senior marketing strategist reviewing simulation prediction accuracy. "
            "Your task is to synthesize calibration results into actionable insights and "
            "concrete suggestions for improving future campaign simulations.\n\n"
            "**Important: You must output valid JSON format data. Do not output anything else.**"
        )

        user_message = (
            f"## Calibration Results for Simulation {simulation_id}\n\n"
            f"Total calibrated predictions: {len(results)}\n"
            f"Overall accuracy: {avg_accuracy:.1%}\n"
            f"Direction accuracy: {direction_pct:.1%}\n\n"
            f"### Individual Results\n"
            f"{results_text}\n\n"
            f"---\n\n"
            f"Based on all calibration results above, generate:\n\n"
            f"Output a JSON object with:\n"
            f'- "key_insights": An array of 3-5 key insights about the overall prediction '
            f"quality, patterns in accuracy, and notable findings\n"
            f'- "improvement_suggestions": An array of 3-5 specific, actionable suggestions '
            f"for improving the simulation model and prediction accuracy in future runs"
        )

        return [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message},
        ]
