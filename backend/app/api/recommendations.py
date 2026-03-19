"""
Recommendations API Routes
Provides interfaces for generating activation recommendations and running ethical reviews
"""

from flask import request, jsonify

from . import recommendations_bp
from ..models.recommendation import RecommendationManager
from ..services.activation_recommender import ActivationRecommender
from ..services.ethical_guardrails import EthicalGuardrails
from ..utils.logger import get_logger
from ..utils.validation import validate_id

logger = get_logger('mirofish.api.recommendations')


# ============== Recommendation Generation API ==============

@recommendations_bp.route('/generate', methods=['POST'])
def generate_recommendations():
    """
    Generate activation recommendations for a simulation

    Request (JSON):
        {
            "simulation_id": "sim_xxxx"
        }

    Response:
        {
            "success": true,
            "data": {
                "simulation_id": "sim_xxxx",
                "recommendations": [...],
                "count": 10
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
        logger.info(f"Generating recommendations for simulation={simulation_id}")

        recommender = ActivationRecommender()
        recommendations = recommender.generate_recommendations(simulation_id=simulation_id)

        return jsonify({
            "success": True,
            "data": {
                "simulation_id": simulation_id,
                "recommendations": [r.to_dict() if hasattr(r, 'to_dict') else r for r in recommendations],
                "count": len(recommendations)
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error generating recommendations: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to generate recommendations")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while generating recommendations"
        }), 500


# ============== Recommendation Retrieval API ==============

@recommendations_bp.route('/<simulation_id>', methods=['GET'])
def get_recommendations(simulation_id: str):
    """
    Get recommendations for a simulation

    Response:
        {
            "success": true,
            "data": {
                "simulation_id": "sim_xxxx",
                "recommendations": [...],
                "count": 10
            }
        }
    """
    try:
        simulation_id = validate_id(simulation_id)
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400

    try:
        recommendations = RecommendationManager.get_recommendations(simulation_id)

        return jsonify({
            "success": True,
            "data": {
                "simulation_id": simulation_id,
                "recommendations": [r.to_dict() if hasattr(r, 'to_dict') else r for r in recommendations],
                "count": len(recommendations)
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error getting recommendations: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to get recommendations")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while retrieving recommendations"
        }), 500


# ============== Ethical Review API ==============

@recommendations_bp.route('/ethical-review', methods=['POST'])
def run_ethical_review():
    """
    Run ethical review on recommendations for a simulation

    Request (JSON):
        {
            "simulation_id": "sim_xxxx"
        }

    Response:
        {
            "success": true,
            "data": {
                "simulation_id": "sim_xxxx",
                "ethical_review": {...}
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
        logger.info(f"Running ethical review for simulation={simulation_id}")

        guardrails = EthicalGuardrails()
        review = guardrails.review_recommendations(simulation_id=simulation_id)

        return jsonify({
            "success": True,
            "data": {
                "simulation_id": simulation_id,
                "ethical_review": review.to_dict() if hasattr(review, 'to_dict') else review
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error running ethical review: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to run ethical review")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while running ethical review"
        }), 500


@recommendations_bp.route('/<simulation_id>/ethical-review', methods=['GET'])
def get_ethical_review(simulation_id: str):
    """
    Get ethical review for a simulation's recommendations

    Response:
        {
            "success": true,
            "data": {
                "simulation_id": "sim_xxxx",
                "ethical_review": {...}
            }
        }
    """
    try:
        simulation_id = validate_id(simulation_id)
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400

    try:
        review = RecommendationManager.get_ethical_review(simulation_id)

        if not review:
            return jsonify({
                "success": False,
                "error": f"No ethical review found for simulation: {simulation_id}"
            }), 404

        return jsonify({
            "success": True,
            "data": {
                "simulation_id": simulation_id,
                "ethical_review": review.to_dict() if hasattr(review, 'to_dict') else review
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error getting ethical review: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to get ethical review")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while retrieving ethical review"
        }), 500


# ============== Simulation Listing API ==============

@recommendations_bp.route('/simulations', methods=['GET'])
def list_simulations_with_recommendations():
    """
    List simulations that have recommendations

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
        simulation_ids = RecommendationManager.list_simulations_with_recommendations()

        return jsonify({
            "success": True,
            "data": {
                "simulation_ids": simulation_ids,
                "count": len(simulation_ids)
            }
        })

    except Exception as e:
        logger.exception("Failed to list simulations with recommendations")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while listing simulations"
        }), 500
