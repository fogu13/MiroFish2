"""
Feedback API Routes
Provides interfaces for uploading, managing, and mapping feedback data
"""

from flask import request, jsonify

from . import feedback_bp
from ..models.feedback import FeedbackManager
from ..services.feedback_ingestion import FeedbackIngestionService
from ..services.feedback_mapper import FeedbackMapper
from ..utils.logger import get_logger
from ..utils.validation import validate_id

logger = get_logger('mirofish.api.feedback')

# Maximum CSV file size in bytes (5MB)
MAX_CSV_SIZE = 5 * 1024 * 1024

# Maximum number of manual feedback entries per request
MAX_MANUAL_ENTRIES = 500


# ============== Feedback Upload API ==============

@feedback_bp.route('/upload/csv', methods=['POST'])
def upload_csv_feedback():
    """
    Upload CSV feedback data

    Request: multipart/form-data
        file: CSV file
        simulation_id: Simulation ID

    Response:
        {
            "success": true,
            "data": {
                "simulation_id": "sim_xxxx",
                "entries": [...],
                "count": 10
            }
        }
    """
    try:
        simulation_id = request.form.get('simulation_id')
        if not simulation_id:
            return jsonify({
                "success": False,
                "error": "Please provide simulation_id"
            }), 400

        if 'file' not in request.files:
            return jsonify({
                "success": False,
                "error": "Please upload a CSV file"
            }), 400

        file = request.files['file']
        if not file.filename:
            return jsonify({
                "success": False,
                "error": "No file selected"
            }), 400

        if not file.filename.lower().endswith('.csv'):
            return jsonify({
                "success": False,
                "error": "Only CSV files are supported"
            }), 400

        logger.info(f"Uploading CSV feedback for simulation={simulation_id}, file={file.filename}")

        # Read CSV content with size limit
        csv_bytes = file.read(MAX_CSV_SIZE + 1)
        if len(csv_bytes) > MAX_CSV_SIZE:
            return jsonify({
                "success": False,
                "error": f"CSV file too large. Maximum size is {MAX_CSV_SIZE // (1024*1024)}MB"
            }), 400

        try:
            csv_content = csv_bytes.decode('utf-8')
        except UnicodeDecodeError:
            return jsonify({
                "success": False,
                "error": "CSV file must be UTF-8 encoded"
            }), 400

        service = FeedbackIngestionService()
        entries = service.ingest_csv(
            simulation_id=simulation_id,
            csv_content=csv_content
        )

        return jsonify({
            "success": True,
            "data": {
                "simulation_id": simulation_id,
                "entries": [e.to_dict() for e in entries],
                "count": len(entries)
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error uploading CSV feedback: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to upload CSV feedback")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while uploading CSV feedback"
        }), 500


@feedback_bp.route('/upload/manual', methods=['POST'])
def upload_manual_feedback():
    """
    Submit manual feedback entries

    Request (JSON):
        {
            "simulation_id": "sim_xxxx",
            "entries": [
                {
                    "segment": "...",
                    "dimension": "...",
                    "metric_name": "...",
                    "value": "...",
                    "direction": "...",
                    "description": "..."
                }
            ]
        }

    Response:
        {
            "success": true,
            "data": {
                "simulation_id": "sim_xxxx",
                "entries": [...],
                "count": 5
            }
        }
    """
    try:
        data = request.get_json() or {}

        simulation_id = data.get('simulation_id')
        entries_data = data.get('entries', [])

        if not simulation_id:
            return jsonify({
                "success": False,
                "error": "Please provide simulation_id"
            }), 400

        if not entries_data:
            return jsonify({
                "success": False,
                "error": "Please provide at least one feedback entry"
            }), 400

        if not isinstance(entries_data, list):
            return jsonify({
                "success": False,
                "error": "entries must be an array"
            }), 400

        if len(entries_data) > MAX_MANUAL_ENTRIES:
            return jsonify({
                "success": False,
                "error": f"Too many entries. Maximum is {MAX_MANUAL_ENTRIES} per request"
            }), 400

        logger.info(f"Submitting {len(entries_data)} manual feedback entries for simulation={simulation_id}")

        service = FeedbackIngestionService()
        entries = service.ingest_manual(
            simulation_id=simulation_id,
            entries_data=entries_data
        )

        return jsonify({
            "success": True,
            "data": {
                "simulation_id": simulation_id,
                "entries": [e.to_dict() for e in entries],
                "count": len(entries)
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error submitting manual feedback: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to submit manual feedback")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while submitting feedback"
        }), 500


# ============== Feedback Retrieval API ==============

@feedback_bp.route('/<simulation_id>', methods=['GET'])
def get_feedback(simulation_id: str):
    """
    Get all feedback for a simulation

    Response:
        {
            "success": true,
            "data": {
                "simulation_id": "sim_xxxx",
                "entries": [...],
                "count": 10
            }
        }
    """
    try:
        simulation_id = validate_id(simulation_id)
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400

    try:
        entries = FeedbackManager.get_feedback(simulation_id)

        return jsonify({
            "success": True,
            "data": {
                "simulation_id": simulation_id,
                "entries": [e.to_dict() for e in entries],
                "count": len(entries)
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error getting feedback: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to get feedback")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while retrieving feedback"
        }), 500


@feedback_bp.route('/<simulation_id>/<feedback_id>', methods=['DELETE'])
def delete_feedback_entry(simulation_id: str, feedback_id: str):
    """
    Delete a feedback entry

    Response:
        {
            "success": true,
            "message": "Feedback entry deleted: fb_xxxx"
        }
    """
    try:
        simulation_id = validate_id(simulation_id)
        feedback_id = validate_id(feedback_id)
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400

    try:
        success = FeedbackManager.delete_feedback_entry(simulation_id, feedback_id)

        if not success:
            return jsonify({
                "success": False,
                "error": f"Feedback entry not found: {feedback_id}"
            }), 404

        return jsonify({
            "success": True,
            "message": f"Feedback entry deleted: {feedback_id}"
        })

    except ValueError as e:
        logger.warning(f"Validation error deleting feedback: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to delete feedback entry")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while deleting feedback"
        }), 500


# ============== Feedback Mapping API ==============

@feedback_bp.route('/map', methods=['POST'])
def map_feedback():
    """
    Map feedback to predictions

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

        logger.info(f"Mapping feedback to predictions for simulation={simulation_id}")

        mapper = FeedbackMapper()
        summary = mapper.map_feedback_to_predictions(simulation_id=simulation_id)

        return jsonify({
            "success": True,
            "data": {
                "simulation_id": simulation_id,
                "summary": summary
            }
        })

    except ValueError as e:
        logger.warning(f"Validation error mapping feedback: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        logger.exception("Failed to map feedback")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while mapping feedback"
        }), 500
