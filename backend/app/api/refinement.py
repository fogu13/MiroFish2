"""
Refinement API Routes
Provides interfaces for generating and managing persona refinements from calibration data
"""

from flask import request, jsonify

from . import refinement_bp
from ..models.refinement import RefinementManager
from ..services.persona_refiner import PersonaRefiner
from ..services.simulation_manager import SimulationManager
from ..utils.logger import get_logger
from ..utils.validation import validate_id

logger = get_logger('mirofish.api.refinement')


# ============== Refinement Generation API ==============

@refinement_bp.route('/generate', methods=['POST'])
def generate_refinements():
    """
    Generate refinements from calibration data

    Request (JSON):
        {
            "simulation_id": "sim_xxxx"
        }

    Response:
        {
            "success": true,
            "data": {
                "simulation_id": "sim_xxxx",
                "refinement": {...}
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
        logger.info(f"Generating refinements for simulation={simulation_id}")

        refiner = PersonaRefiner()
        refinement = refiner.generate_refinements(simulation_id=simulation_id)

        return jsonify({
            "success": True,
            "data": {
                "simulation_id": simulation_id,
                "refinement": refinement.to_dict() if hasattr(refinement, 'to_dict') else refinement
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error generating refinements: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to generate refinements")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while generating refinements"
        }), 500


# ============== Refinement Retrieval API ==============

@refinement_bp.route('/<simulation_id>', methods=['GET'])
def get_refinement(simulation_id: str):
    """
    Get refinement for a simulation

    Response:
        {
            "success": true,
            "data": {
                "simulation_id": "sim_xxxx",
                "refinement": {...}
            }
        }
    """
    try:
        simulation_id = validate_id(simulation_id)
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400

    try:
        refinement = RefinementManager.get_refinement(simulation_id)

        if not refinement:
            return jsonify({
                "success": False,
                "error": f"No refinement found for simulation: {simulation_id}"
            }), 404

        return jsonify({
            "success": True,
            "data": {
                "simulation_id": simulation_id,
                "refinement": refinement.to_dict() if hasattr(refinement, 'to_dict') else refinement
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error getting refinement: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to get refinement")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while retrieving refinement"
        }), 500


@refinement_bp.route('/list', methods=['GET'])
def list_refinements():
    """
    List all refinement sets

    Response:
        {
            "success": true,
            "data": {
                "refinements": [...],
                "count": 5
            }
        }
    """
    try:
        refinements = RefinementManager.list_refinements()

        return jsonify({
            "success": True,
            "data": {
                "refinements": [r.to_dict() if hasattr(r, 'to_dict') else r for r in refinements],
                "count": len(refinements)
            }
        })

    except Exception as e:
        logger.exception("Failed to list refinements")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while listing refinements"
        }), 500


# ============== Refinement Application API ==============

@refinement_bp.route('/apply', methods=['POST'])
def apply_refinements():
    """
    Apply refinements to a simulation config (preview)

    Request (JSON):
        {
            "source_simulation_id": "sim_xxxx",
            "target_simulation_id": "sim_yyyy"
        }

    Response:
        {
            "success": true,
            "data": {
                "source_simulation_id": "sim_xxxx",
                "target_simulation_id": "sim_yyyy",
                "modified_config": {...}
            }
        }
    """
    try:
        data = request.get_json() or {}

        source_simulation_id = data.get('source_simulation_id')
        target_simulation_id = data.get('target_simulation_id')

        if not source_simulation_id:
            return jsonify({
                "success": False,
                "error": "Please provide source_simulation_id"
            }), 400

        if not target_simulation_id:
            return jsonify({
                "success": False,
                "error": "Please provide target_simulation_id"
            }), 400

        source_simulation_id = validate_id(source_simulation_id)
        target_simulation_id = validate_id(target_simulation_id)
        logger.info(f"Applying refinements from simulation={source_simulation_id} to simulation={target_simulation_id}")

        # Load refinement for source
        refinement = RefinementManager.get_refinement(source_simulation_id)
        if not refinement:
            return jsonify({
                "success": False,
                "error": f"No refinement found for source simulation: {source_simulation_id}"
            }), 404

        # Load the target simulation's config
        sim_manager = SimulationManager()
        target_config = sim_manager.get_simulation_config(target_simulation_id)
        if not target_config:
            return jsonify({
                "success": False,
                "error": f"No simulation config found for target simulation: {target_simulation_id}"
            }), 404

        # Apply refinements to target config
        refiner = PersonaRefiner()
        modified_config = refiner.apply_refinements_to_config(
            refinement=refinement,
            simulation_config=target_config
        )

        return jsonify({
            "success": True,
            "data": {
                "source_simulation_id": source_simulation_id,
                "target_simulation_id": target_simulation_id,
                "modified_config": modified_config.to_dict() if hasattr(modified_config, 'to_dict') else modified_config
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error applying refinements: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to apply refinements")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while applying refinements"
        }), 500
