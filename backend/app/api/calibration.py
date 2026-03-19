"""
Calibration API Routes
Provides interfaces for running calibration and retrieving calibration results
"""

from flask import request, jsonify

from . import calibration_bp
from ..models.calibration import CalibrationManager
from ..services.calibration_engine import CalibrationEngine
from ..utils.logger import get_logger
from ..utils.validation import validate_id

logger = get_logger('mirofish.api.calibration')


# ============== Calibration Execution API ==============

@calibration_bp.route('/run', methods=['POST'])
def run_calibration():
    """
    Run calibration for a simulation

    Request (JSON):
        {
            "simulation_id": "sim_xxxx"
        }

    Response:
        {
            "success": true,
            "data": {
                "simulation_id": "sim_xxxx",
                "summary": {...}
            }
        }
    """
    try:
        data = request.get_json() or {}

        simulation_id = data.get('simulation_id')
        if not simulation_id:
            return jsonify({
                "success": False,
                "error": "Please provide simulation_id"
            }), 400

        simulation_id = validate_id(simulation_id)
        logger.info(f"Running calibration for simulation={simulation_id}")

        engine = CalibrationEngine()
        summary = engine.run_calibration(simulation_id=simulation_id)

        return jsonify({
            "success": True,
            "data": {
                "simulation_id": simulation_id,
                "summary": summary.to_dict() if hasattr(summary, 'to_dict') else summary
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error running calibration: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to run calibration")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while running calibration"
        }), 500


# ============== Calibration Results API ==============

@calibration_bp.route('/<simulation_id>/results', methods=['GET'])
def get_calibration_results(simulation_id: str):
    """
    Get calibration results for a simulation

    Response:
        {
            "success": true,
            "data": {
                "simulation_id": "sim_xxxx",
                "results": [...],
                "count": 10
            }
        }
    """
    try:
        simulation_id = validate_id(simulation_id)
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400

    try:
        results = CalibrationManager.get_results(simulation_id)

        return jsonify({
            "success": True,
            "data": {
                "simulation_id": simulation_id,
                "results": [r.to_dict() for r in results],
                "count": len(results)
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error getting calibration results: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to get calibration results")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while retrieving calibration results"
        }), 500


@calibration_bp.route('/<simulation_id>/summary', methods=['GET'])
def get_calibration_summary(simulation_id: str):
    """
    Get calibration summary for a simulation

    Response:
        {
            "success": true,
            "data": {
                "simulation_id": "sim_xxxx",
                "summary": {...}
            }
        }
    """
    try:
        simulation_id = validate_id(simulation_id)
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400

    try:
        summary = CalibrationManager.get_summary(simulation_id)

        if not summary:
            return jsonify({
                "success": False,
                "error": f"No calibration summary found for simulation: {simulation_id}"
            }), 404

        return jsonify({
            "success": True,
            "data": {
                "simulation_id": simulation_id,
                "summary": summary.to_dict() if hasattr(summary, 'to_dict') else summary
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error getting calibration summary: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to get calibration summary")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while retrieving calibration summary"
        }), 500


@calibration_bp.route('/simulations', methods=['GET'])
def list_calibrated_simulations():
    """
    List simulations that have calibration results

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
        simulation_ids = CalibrationManager.list_calibrated_simulations()

        return jsonify({
            "success": True,
            "data": {
                "simulation_ids": simulation_ids,
                "count": len(simulation_ids)
            }
        })

    except Exception as e:
        logger.exception("Failed to list calibrated simulations")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while listing calibrated simulations"
        }), 500
