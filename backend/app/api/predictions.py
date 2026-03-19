"""
Predictions API Routes
Provides interfaces for extracting and managing predictions from simulation reports
"""

from flask import request, jsonify

from . import predictions_bp
from ..models.prediction import PredictionManager
from ..services.prediction_extractor import PredictionExtractor
from ..utils.logger import get_logger
from ..utils.validation import validate_id

logger = get_logger('mirofish.api.predictions')


# ============== Prediction Extraction API ==============

@predictions_bp.route('/extract', methods=['POST'])
def extract_predictions():
    """
    Extract predictions from a simulation report

    Request (JSON):
        {
            "simulation_id": "sim_xxxx",
            "report_id": "report_xxxx"
        }

    Response:
        {
            "success": true,
            "data": {
                "simulation_id": "sim_xxxx",
                "predictions": [...],
                "count": 10
            }
        }
    """
    try:
        data = request.get_json() or {}

        simulation_id = data.get('simulation_id')
        report_id = data.get('report_id')

        if not simulation_id:
            return jsonify({
                "success": False,
                "error": "Please provide simulation_id"
            }), 400

        if not report_id:
            return jsonify({
                "success": False,
                "error": "Please provide report_id"
            }), 400

        simulation_id = validate_id(simulation_id)
        report_id = validate_id(report_id)

        logger.info(f"Extracting predictions for simulation={simulation_id}, report={report_id}")

        extractor = PredictionExtractor()
        predictions = extractor.extract_predictions(
            simulation_id=simulation_id,
            report_id=report_id
        )

        return jsonify({
            "success": True,
            "data": {
                "simulation_id": simulation_id,
                "predictions": [p.to_dict() for p in predictions],
                "count": len(predictions)
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error extracting predictions: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to extract predictions")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while extracting predictions"
        }), 500


# ============== Prediction Retrieval API ==============

@predictions_bp.route('/<simulation_id>', methods=['GET'])
def get_predictions(simulation_id: str):
    """
    Get all predictions for a simulation

    Response:
        {
            "success": true,
            "data": {
                "simulation_id": "sim_xxxx",
                "predictions": [...],
                "count": 10
            }
        }
    """
    try:
        simulation_id = validate_id(simulation_id)
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400

    try:
        predictions = PredictionManager.get_predictions(simulation_id)

        return jsonify({
            "success": True,
            "data": {
                "simulation_id": simulation_id,
                "predictions": [p.to_dict() for p in predictions],
                "count": len(predictions)
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error getting predictions: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to get predictions")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while retrieving predictions"
        }), 500


@predictions_bp.route('/simulations', methods=['GET'])
def list_simulations_with_predictions():
    """
    List simulations that have predictions

    Response:
        {
            "success": true,
            "data": {
                "simulation_ids": [...],
                "count": 5
            }
        }
    """
    try:
        simulation_ids = PredictionManager.list_simulations_with_predictions()

        return jsonify({
            "success": True,
            "data": {
                "simulation_ids": simulation_ids,
                "count": len(simulation_ids)
            }
        })

    except Exception as e:
        logger.exception("Failed to list simulations with predictions")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while listing simulations"
        }), 500
