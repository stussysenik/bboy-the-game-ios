"""
Spatial Abstraction Layer: Torso-relative coordinates, Center of Mass, scale invariance.
OpenSpec PRD Section 2.1: The Cuboid Scale Moat.
"""

import numpy as np
import cv2
import time
from dataclasses import dataclass, field
from typing import List, Tuple, Optional
from config.settings import COCO_SHOULDER_L, COCO_SHOULDER_R, COCO_HIP_L, COCO_HIP_R


@dataclass
class PoseState:
    center_of_mass: Tuple[int, int] = (0, 0)
    velocity: float = 0.0
    vertical_drift: float = 0.0
    limb_history_wrist: List[List[int]] = field(default_factory=list)
    limb_history_ankle: List[List[int]] = field(default_factory=list)
    history_max_len: int = 20


def compute_center_of_mass(kps: np.ndarray) -> Tuple[float, float]:
    """Compute Center of Mass (CoM) from COCO torso keypoints."""
    # Torso indices: L Shoulder, R Shoulder, L Hip, R Hip
    torso_idx = [5, 6, 11, 12]
    pts = kps[torso_idx, :2]
    valid = np.all(pts > 0, axis=1)
    if not np.any(valid):
        return (0.0, 0.0)
    com = np.mean(pts[valid], axis=0)
    return (float(com[0]), float(com[1]))


def compute_velocity_spine_norm(
    current_com: Tuple[float, float],
    prev_com: Optional[Tuple[float, float]],
    spine_len: float,
    dt: float
) -> float:
    """Compute velocity normalized by spine length (biological invariant)."""
    if prev_com is None or spine_len <= 0 or dt <= 0:
        return 0.0
    
    dx = current_com[0] - prev_com[0]
    dy = current_com[1] - prev_com[1]
    dist = np.sqrt(dx**2 + dy**2)
    
    # Velocity in spine-lengths per second
    return (dist / spine_len) / dt


def push_limb_history(
    history: List[List[int]], point: List[int], max_len: int = 20
) -> List[List[int]]:
    if point[0] <= 0 or point[1] <= 0:
        return history
    history.append(point)
    if len(history) > max_len:
        history = history[-max_len:]
    return history


def normalize_scale(value: float, scale_factor: float) -> float:
    if scale_factor == 0:
        return value
    return value / scale_factor


def compute_spine_length(kps: np.ndarray) -> float:
    spine_idx = [COCO_SHOULDER_L, COCO_SHOULDER_R, COCO_HIP_L, COCO_HIP_R]
    pts = kps[spine_idx, :2]
    valid = np.all(pts > 0, axis=1)
    if not np.all(valid):
        return 0.0
    neck = np.mean(pts[:2], axis=0)
    pelvis = np.mean(pts[2:], axis=0)
    return float(np.linalg.norm(neck - pelvis))


def compute_com_spine_norm(kps: np.ndarray, spine_len: float) -> Tuple[float, float]:
    spine_idx = [COCO_SHOULDER_L, COCO_SHOULDER_R, COCO_HIP_L, COCO_HIP_R]
    pts = kps[spine_idx, :2]
    valid = np.all(pts > 0, axis=1)
    if not np.all(valid):
        return (0.0, 0.0)
    if spine_len == 0:
        return (0.0, 0.0)
    com = np.mean(pts[valid], axis=0)
    return (float(com[0] / spine_len), float(com[1] / spine_len))
