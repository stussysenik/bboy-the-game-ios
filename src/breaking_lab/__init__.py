"""breaking-lab — motion research over the BRACE breakdancing keypoint dataset.

Logic lives here (pure, testable, data-oriented). The marimo notebook stays a
dumb UI layer that calls into this package — UI/logic segregation.
"""

from breaking_lab.experiments import load_runs, log_run
from breaking_lab.keypoints import (
    COCO_KEYPOINTS,
    load_keypoints,
    normalize_pose,
)
from breaking_lab.store import keypoint_db

__all__ = [
    "COCO_KEYPOINTS",
    "load_keypoints",
    "normalize_pose",
    "keypoint_db",
    "log_run",
    "load_runs",
]
