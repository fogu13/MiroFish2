"""
API Routes Module
"""

from flask import Blueprint

graph_bp = Blueprint('graph', __name__)
simulation_bp = Blueprint('simulation', __name__)
report_bp = Blueprint('report', __name__)
demo_bp = Blueprint('demo', __name__)
predictions_bp = Blueprint('predictions', __name__)
feedback_bp = Blueprint('feedback', __name__)
calibration_bp = Blueprint('calibration', __name__)
refinement_bp = Blueprint('refinement', __name__)
recommendations_bp = Blueprint('recommendations', __name__)

from . import graph  # noqa: E402, F401
from . import simulation  # noqa: E402, F401
from . import report  # noqa: E402, F401
from . import demo  # noqa: E402, F401
from . import predictions  # noqa: E402, F401
from . import feedback  # noqa: E402, F401
from . import calibration  # noqa: E402, F401
from . import refinement  # noqa: E402, F401
from . import recommendations  # noqa: E402, F401

