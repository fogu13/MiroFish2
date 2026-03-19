"""
Demo API Routes — Lightweight endpoint for the SimSend landing page.
Orchestrates the full MiroFish pipeline in a single background task
with constrained settings to keep costs low.
"""

import os
import re
import json
import time
import uuid
import threading
from datetime import datetime, timezone

from flask import request, jsonify

from . import demo_bp
from ..config import Config
from ..utils.logger import get_logger
from ..services.ontology_generator import OntologyGenerator
from ..services.graph_builder import GraphBuilderService
from ..services.text_processor import TextProcessor
from ..services.simulation_manager import SimulationManager
from ..services.simulation_runner import SimulationRunner, RunnerStatus
from ..services.report_agent import ReportAgent
from ..models.project import ProjectManager
from ..models.task import TaskManager

logger = get_logger('mirofish.api.demo')

# ============== In-memory state ==============

# Rate limiting: { email: timestamp, "__global_date__": "YYYY-MM-DD", "__global_count__": int }
_rate_limits = {}
_rate_lock = threading.Lock()

MAX_PER_EMAIL_SECONDS = 86400  # 24 hours
MAX_GLOBAL_PER_DAY = 50

# Demo task tracking: { task_id: { step, step_name, progress, status, error, report_id, project_id, simulation_id } }
_demo_tasks = {}
_tasks_lock = threading.Lock()

# Guided demo cache: pre-computed KPN campaign results
_guided_cache = {}
_guided_lock = threading.Lock()

# Constrained settings
DEMO_MAX_ROUNDS = 3
DEMO_PLATFORM = 'reddit'


def _check_rate_limit(email):
    """Check and update rate limits. Returns (allowed, error_message)."""
    now = time.time()
    today = datetime.now(timezone.utc).strftime('%Y-%m-%d')

    with _rate_lock:
        # Per-email check
        last_time = _rate_limits.get(email)
        if last_time and (now - last_time) < MAX_PER_EMAIL_SECONDS:
            return False, 'One simulation per email per day. Join the waitlist for unlimited access.'

        # Global daily check
        if _rate_limits.get('__global_date__') != today:
            _rate_limits['__global_date__'] = today
            _rate_limits['__global_count__'] = 0

        if _rate_limits.get('__global_count__', 0) >= MAX_GLOBAL_PER_DAY:
            return False, 'Daily simulation limit reached. Join the waitlist for early access.'

        # Update limits
        _rate_limits[email] = now
        _rate_limits['__global_count__'] = _rate_limits.get('__global_count__', 0) + 1

    return True, None


def _update_task(task_id, step, step_name, progress, status='running',
                 error=None, report_id=None, project_id=None, simulation_id=None):
    """Update demo task state, preserving existing resource IDs."""
    with _tasks_lock:
        existing = _demo_tasks.get(task_id, {})
        _demo_tasks[task_id] = {
            'step': step,
            'step_name': step_name,
            'progress': progress,
            'status': status,
            'error': error,
            'report_id': report_id or existing.get('report_id'),
            'project_id': project_id or existing.get('project_id'),
            'simulation_id': simulation_id or existing.get('simulation_id'),
            'updated_at': time.time()
        }


def _run_pipeline(task_id, brief, email, update_guided_cache=False):
    """Run the full MiroFish pipeline in a background thread."""
    try:
        # Step 1: Ontology Generation
        _update_task(task_id, 1, 'ontology', 0.0)
        logger.info(f"Demo [{task_id}]: Starting ontology generation")

        project = ProjectManager.create_project(name=f'SimSend Demo — {email}')
        project.simulation_requirement = brief
        ProjectManager.save_extracted_text(project.project_id, brief)
        ProjectManager.save_project(project)

        _update_task(task_id, 1, 'ontology', 0.1, project_id=project.project_id)

        generator = OntologyGenerator()
        ontology = generator.generate(
            document_texts=[brief],
            simulation_requirement=brief
        )

        project.ontology = ontology
        project.analysis_summary = ontology.get('analysis_summary', '')
        project.total_text_length = len(brief)
        ProjectManager.save_project(project)

        _update_task(task_id, 1, 'ontology', 1.0, project_id=project.project_id)
        logger.info(f"Demo [{task_id}]: Ontology generated")

        # Step 2: Graph Building
        _update_task(task_id, 2, 'graph', 0.0, project_id=project.project_id)
        logger.info(f"Demo [{task_id}]: Starting graph build")

        builder = GraphBuilderService(api_key=Config.ZEP_API_KEY)
        graph_name = f'demo_{task_id[:8]}'
        graph_id = builder.create_graph(graph_name)
        builder.set_ontology(graph_id, ontology)

        chunks = TextProcessor.split_text(brief, chunk_size=500, chunk_overlap=50)

        def graph_progress(msg, ratio):
            _update_task(task_id, 2, 'graph', min(ratio, 0.95),
                         project_id=project.project_id)

        episode_uuids = builder.add_text_batches(
            graph_id, chunks, batch_size=3, progress_callback=graph_progress
        )
        builder._wait_for_episodes(episode_uuids, progress_callback=graph_progress, timeout=300)

        project.graph_id = graph_id
        ProjectManager.save_project(project)

        _update_task(task_id, 2, 'graph', 1.0, project_id=project.project_id)
        logger.info(f"Demo [{task_id}]: Graph built — {graph_id}")

        # Step 3: Simulation Preparation
        _update_task(task_id, 3, 'preparation', 0.0, project_id=project.project_id)
        logger.info(f"Demo [{task_id}]: Starting simulation preparation")

        manager = SimulationManager()
        sim_state = manager.create_simulation(
            project_id=project.project_id,
            graph_id=graph_id,
            enable_twitter=False,
            enable_reddit=True
        )

        _update_task(task_id, 3, 'preparation', 0.1,
                     project_id=project.project_id,
                     simulation_id=sim_state.simulation_id)

        def prep_progress(stage, progress, message, **kwargs):
            _update_task(task_id, 3, 'preparation', min(progress / 100.0, 0.95),
                         project_id=project.project_id,
                         simulation_id=sim_state.simulation_id)

        manager.prepare_simulation(
            simulation_id=sim_state.simulation_id,
            simulation_requirement=brief,
            document_text=brief,
            use_llm_for_profiles=True,
            progress_callback=prep_progress
        )

        _update_task(task_id, 3, 'preparation', 1.0,
                     project_id=project.project_id,
                     simulation_id=sim_state.simulation_id)
        logger.info(f"Demo [{task_id}]: Simulation prepared — {sim_state.simulation_id}")

        # Step 4: Simulation Execution
        _update_task(task_id, 4, 'simulation', 0.0,
                     project_id=project.project_id,
                     simulation_id=sim_state.simulation_id)
        logger.info(f"Demo [{task_id}]: Starting simulation run (max_rounds={DEMO_MAX_ROUNDS})")

        SimulationRunner.start_simulation(
            simulation_id=sim_state.simulation_id,
            platform=DEMO_PLATFORM,
            max_rounds=DEMO_MAX_ROUNDS,
            enable_graph_memory_update=False
        )

        # Poll until simulation completes
        max_polls = 120  # 6 min at 3s
        for poll_i in range(max_polls):
            time.sleep(3)
            run_state = SimulationRunner.get_run_state(sim_state.simulation_id)
            if run_state is None:
                continue

            total = run_state.total_rounds or DEMO_MAX_ROUNDS
            current = run_state.current_round or 0
            progress = min(current / max(total, 1), 0.95)
            _update_task(task_id, 4, 'simulation', progress,
                         project_id=project.project_id,
                         simulation_id=sim_state.simulation_id)

            if run_state.runner_status in (RunnerStatus.COMPLETED,):
                break
            if run_state.runner_status in (RunnerStatus.FAILED, RunnerStatus.STOPPED):
                raise RuntimeError(f'Simulation failed: {run_state.error or "unknown error"}')

        _update_task(task_id, 4, 'simulation', 1.0,
                     project_id=project.project_id,
                     simulation_id=sim_state.simulation_id)
        logger.info(f"Demo [{task_id}]: Simulation completed")

        # Step 5: Report Generation
        _update_task(task_id, 5, 'report', 0.0,
                     project_id=project.project_id,
                     simulation_id=sim_state.simulation_id)
        logger.info(f"Demo [{task_id}]: Starting report generation")

        agent = ReportAgent(
            graph_id=graph_id,
            simulation_id=sim_state.simulation_id,
            simulation_requirement=brief
        )

        def report_progress(stage, progress, message):
            _update_task(task_id, 5, 'report', min(progress / 100.0, 0.95),
                         project_id=project.project_id,
                         simulation_id=sim_state.simulation_id)

        report = agent.generate_report(progress_callback=report_progress)

        _update_task(task_id, 5, 'report', 1.0, status='complete',
                     report_id=report.report_id,
                     project_id=project.project_id,
                     simulation_id=sim_state.simulation_id)
        logger.info(f"Demo [{task_id}]: Report generated — {report.report_id}")

        # Update guided demo cache if this was a guided demo run
        if update_guided_cache:
            with _guided_lock:
                _guided_cache.update({
                    'project_id': project.project_id,
                    'simulation_id': sim_state.simulation_id,
                    'report_id': report.report_id,
                    'status': 'complete',
                    'task_id': task_id,
                    'cached_at': time.time()
                })
            logger.info(f"Demo [{task_id}]: Guided demo cache updated")

    except Exception as e:
        logger.error(f"Demo [{task_id}]: Pipeline failed — {str(e)}")
        with _tasks_lock:
            current = _demo_tasks.get(task_id, {})
            _update_task(
                task_id,
                current.get('step', 1),
                current.get('step_name', 'unknown'),
                current.get('progress', 0),
                status='error',
                error=str(e),
                project_id=current.get('project_id'),
                simulation_id=current.get('simulation_id')
            )


def _load_kpn_brief():
    """Load the KPN campaign brief for the guided demo."""
    # Try multiple possible locations
    candidates = [
        os.path.join(os.path.dirname(__file__), '../../../../kpn_campaign_brief.md'),
        os.path.join(os.path.dirname(__file__), '../../../kpn_campaign_brief.md'),
    ]
    for path in candidates:
        abspath = os.path.abspath(path)
        if os.path.exists(abspath):
            with open(abspath, 'r', encoding='utf-8') as f:
                return f.read()
    return None


# ============== API Endpoints ==============

@demo_bp.route('/simulate', methods=['POST'])
def start_demo_simulation():
    """Start a constrained simulation from a campaign brief."""
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'Request body required'}), 400

    brief = (data.get('brief') or '').strip()
    email = (data.get('email') or '').strip().lower()

    # Validate email
    if not email or not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
        return jsonify({'success': False, 'error': 'Valid email address required'}), 400

    # Validate brief
    if len(brief) < 50:
        return jsonify({'success': False, 'error': 'Campaign brief must be at least 50 characters'}), 400
    if len(brief) > 2000:
        return jsonify({'success': False, 'error': 'Campaign brief must be under 2000 characters'}), 400

    # Check API keys
    errors = Config.validate()
    if errors:
        logger.error(f"Demo: Config validation failed — {errors}")
        return jsonify({'success': False, 'error': 'Simulation engine is not configured'}), 503

    # Rate limit check
    allowed, rate_error = _check_rate_limit(email)
    if not allowed:
        return jsonify({'success': False, 'error': rate_error}), 429

    # Create task and start pipeline
    task_id = str(uuid.uuid4())[:12]
    _update_task(task_id, 1, 'ontology', 0.0, status='running')

    thread = threading.Thread(target=_run_pipeline, args=(task_id, brief, email), daemon=True)
    thread.start()

    return jsonify({
        'success': True,
        'data': {
            'task_id': task_id
        }
    })


@demo_bp.route('/status/<task_id>', methods=['GET'])
def get_demo_status(task_id):
    """Get the current progress of a demo simulation, including resource IDs."""
    with _tasks_lock:
        task = _demo_tasks.get(task_id)

    if not task:
        return jsonify({'success': False, 'error': 'Task not found'}), 404

    return jsonify({
        'success': True,
        'data': {
            'step': task['step'],
            'step_name': task['step_name'],
            'progress': task['progress'],
            'status': task['status'],
            'error': task.get('error'),
            'project_id': task.get('project_id'),
            'simulation_id': task.get('simulation_id'),
            'report_id': task.get('report_id')
        }
    })


@demo_bp.route('/result/<task_id>', methods=['GET'])
def get_demo_result(task_id):
    """Get the final report for a completed demo simulation."""
    with _tasks_lock:
        task = _demo_tasks.get(task_id)

    if not task:
        return jsonify({'success': False, 'error': 'Task not found'}), 404

    if task['status'] != 'complete':
        return jsonify({
            'success': False,
            'error': 'Simulation not yet complete',
            'data': {'status': task['status']}
        }), 400

    report_id = task.get('report_id')
    if not report_id:
        return jsonify({'success': False, 'error': 'No report available'}), 500

    # Read the report markdown
    report_dir = os.path.join(Config.UPLOAD_FOLDER, 'reports', report_id)
    report_json_path = os.path.join(report_dir, 'report.json')
    markdown_content = ''

    try:
        if os.path.exists(report_json_path):
            with open(report_json_path, 'r', encoding='utf-8') as f:
                report_data = json.load(f)
                markdown_content = report_data.get('markdown_content', '')

        # Fallback: read section files
        if not markdown_content:
            sections = []
            for fname in sorted(os.listdir(report_dir)):
                if fname.startswith('section_') and fname.endswith('.md'):
                    with open(os.path.join(report_dir, fname), 'r', encoding='utf-8') as f:
                        sections.append(f.read())
            markdown_content = '\n\n'.join(sections)
    except Exception as e:
        logger.error(f"Demo [{task_id}]: Failed to read report — {str(e)}")
        return jsonify({'success': False, 'error': 'Failed to read report'}), 500

    return jsonify({
        'success': True,
        'data': {
            'report_markdown': markdown_content
        }
    })


# ============== Guided Demo Endpoints ==============

@demo_bp.route('/guided', methods=['GET'])
def get_guided_demo():
    """Get cached guided demo resource IDs for the KPN campaign example."""
    with _guided_lock:
        if _guided_cache and _guided_cache.get('status') == 'complete':
            return jsonify({
                'success': True,
                'data': {
                    'project_id': _guided_cache['project_id'],
                    'simulation_id': _guided_cache['simulation_id'],
                    'report_id': _guided_cache['report_id'],
                    'task_id': _guided_cache.get('task_id'),
                    'cached_at': _guided_cache.get('cached_at')
                }
            })

    return jsonify({'success': False, 'error': 'No cached demo available. Use POST /api/demo/guided/start to generate one.'}), 404


@demo_bp.route('/guided/start', methods=['POST'])
def start_guided_demo():
    """Start a fresh guided demo pipeline using the KPN campaign brief."""
    # Check if already running
    with _guided_lock:
        running_task = _guided_cache.get('task_id')
        if running_task:
            with _tasks_lock:
                existing = _demo_tasks.get(running_task, {})
                if existing.get('status') == 'running':
                    return jsonify({
                        'success': True,
                        'data': {'task_id': running_task, 'message': 'Guided demo already running'}
                    })

    # Load KPN brief
    brief = _load_kpn_brief()
    if not brief:
        return jsonify({'success': False, 'error': 'KPN campaign brief not found'}), 500

    # Truncate brief to 2000 chars for the demo (it may be longer)
    if len(brief) > 2000:
        brief = brief[:2000]

    # Check API keys
    errors = Config.validate()
    if errors:
        return jsonify({'success': False, 'error': 'Simulation engine is not configured'}), 503

    # Create task and start pipeline
    task_id = str(uuid.uuid4())[:12]
    _update_task(task_id, 1, 'ontology', 0.0, status='running')

    with _guided_lock:
        _guided_cache['task_id'] = task_id
        _guided_cache['status'] = 'running'

    thread = threading.Thread(
        target=_run_pipeline,
        args=(task_id, brief, 'guided-demo@simsend.io'),
        kwargs={'update_guided_cache': True},
        daemon=True
    )
    thread.start()

    return jsonify({
        'success': True,
        'data': {
            'task_id': task_id
        }
    })
