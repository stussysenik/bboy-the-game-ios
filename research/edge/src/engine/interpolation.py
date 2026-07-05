"""
Transition Interpolation: Cubic spline on bounding box during TRANSITION gaps,
skeleton alpha-fade, and back-calculated Go-Down impulse.
OpenSpec: transition-interpolation spec.
"""

import numpy as np
from scipy.interpolate import CubicSpline
from typing import List


def spline_bridge(
    box_a: List[float],
    box_b: List[float],
    n_frames: int,
) -> List[List[float]]:
    xs = np.array([0, n_frames + 1])
    ys = np.array([box_a, box_b])
    t_new = np.arange(1, n_frames + 1)
    splines = [CubicSpline(xs, ys[:, i]) for i in range(4)]
    return [[float(s(t)) for s in splines] for t in t_new]


def alpha_fade_schedule(
    frame_idx: int,
    gap_start: int,
    n_fade: int = 3,
) -> float:
    frame_in_gap = frame_idx - gap_start
    if frame_in_gap < 0:
        return 1.0
    if frame_in_gap >= n_fade:
        return 0.0
    return 1.0 - (frame_in_gap + 1) / n_fade


def back_calc_impulse(
    kps_3frames: np.ndarray,
    prev_velocity: float,
    dt: float,
) -> float:
    if kps_3frames.shape[0] < 2:
        return 0.0
    dv = np.linalg.norm(kps_3frames[-1] - kps_3frames[0]) / dt
    return dv
