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


def compute_center_of_mass(contour: np.ndarray, frame_width: int, frame_height: int) -> Tuple[int, int]:
    M = cv2.moments(contour)
    if M["m00"] == 0:
        return (frame_width // 2, frame_height // 2)
    return (int(M["m10"] / M["m00"]), int(M["m01"] / M["m00"]))


def compute_velocity_scalar(
    contour: np.ndarray, frame_width: int, frame_height: int
) -> float:
    area = cv2.contourArea(contour)
    coverage = area / (frame_width * frame_height)
    return coverage * 500.0


def detect_motion_contours(
    gray: np.ndarray, prev_gray: Optional[np.ndarray], threshold: int = 20
) -> Tuple[List[np.ndarray], np.ndarray]:
    if prev_gray is None:
        return [], gray

    delta = cv2.absdiff(gray, prev_gray)
    _, thresh = cv2.threshold(delta, threshold, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return contours, thresh


def push_limb_history(
    history: List[List[int]], point: List[int], max_len: int = 20
) -> List[List[int]]:
    history.append(point)
    if len(history) > max_len:
        history = history[-max_len:]
    return history


def simulate_limb_offset(
    com: Tuple[int, int], amplitude: float = 80.0, frequency: float = 5.0
) -> Tuple[List[int], List[int], List[int], List[int]]:
    t = time.time()
    wrist_r = [
        com[0] + int(np.sin(t * frequency) * amplitude),
        com[1] + int(np.cos(t * frequency) * amplitude * 0.5),
    ]
    wrist_l = [
        com[0] + int(np.sin(t * frequency + np.pi) * amplitude),
        com[1] + int(np.cos(t * frequency + np.pi) * amplitude * 0.5),
    ]
    ankle_r = [
        com[0] + int(np.sin(t * frequency * 0.7) * amplitude * 0.6),
        com[1] + int(np.cos(t * frequency * 0.7) * amplitude * 1.2 + amplitude * 0.8),
    ]
    ankle_l = [
        com[0] + int(np.sin(t * frequency * 0.7 + np.pi) * amplitude * 0.6),
        com[1] + int(np.cos(t * frequency * 0.7 + np.pi) * amplitude * 1.2 + amplitude * 0.8),
    ]
    return wrist_r, wrist_l, ankle_r, ankle_l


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
