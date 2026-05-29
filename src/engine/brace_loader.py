"""
BRACE Dataset Keypoints Loader.
COCO 17-joint format => EDGE spatial abstraction layer.
Supports interpolated keypoints (JSON) + manual keypoints (NPZ fallback).
"""

import json
import os
import numpy as np
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional
from src.engine.spatial import compute_spine_length

COCO_JOINTS = {
    "nose": 0, "left_eye": 1, "right_eye": 2, "left_ear": 3, "right_ear": 4,
    "left_shoulder": 5, "right_shoulder": 6, "left_elbow": 7, "right_elbow": 8,
    "left_wrist": 9, "right_wrist": 10, "left_hip": 11, "right_hip": 12,
    "left_knee": 13, "right_knee": 14, "left_ankle": 15, "right_ankle": 16,
}

COCO_SKELETON_EDGES = [
    (5, 6), (5, 11), (6, 12), (11, 12),
    (5, 7), (7, 9), (6, 8), (8, 10),
    (11, 13), (13, 15), (12, 14), (14, 16),
    (0, 1), (0, 2), (1, 2), (1, 3), (2, 4),
]

TORSO_JOINTS = [
    COCO_JOINTS["left_shoulder"],
    COCO_JOINTS["right_shoulder"],
    COCO_JOINTS["left_hip"],
    COCO_JOINTS["right_hip"],
]


@dataclass
class BRACEFrame:
    frame_idx: int
    keypoints: np.ndarray
    box: Tuple[float, float, float, float]
    com: Tuple[float, float] = (0.0, 0.0)
    torso_length: float = 0.0
    spine_length: float = 0.0

    @property
    def joints_2d(self) -> np.ndarray:
        return self.keypoints[:, :2]


@dataclass
class BRACESequence:
    video_id: str
    frames: List[BRACEFrame] = field(default_factory=list)
    _frame_map: Dict[int, BRACEFrame] = field(default_factory=dict)

    def add_frame(self, frame: BRACEFrame) -> None:
        self.frames.append(frame)
        self._frame_map[frame.frame_idx] = frame

    def get(self, frame_idx: int) -> Optional[BRACEFrame]:
        return self._frame_map.get(frame_idx)

    def sort(self) -> None:
        self.frames.sort(key=lambda f: f.frame_idx)

    def __len__(self) -> int:
        return len(self.frames)


def load_brace_sequence(
    dataset_root: str,
    video_id: str,
    manual_root: Optional[str] = None,
) -> BRACESequence:
    seq = BRACESequence(video_id=video_id)

    json_dir = _find_keypoints_dir(dataset_root, video_id)
    if json_dir is None:
        raise FileNotFoundError(f"No keypoints found for {video_id} in {dataset_root}")

    for jf in sorted(Path(json_dir).glob("*.json")):
        with open(jf) as f:
            data = json.load(f)
        for frame_id_str, frame_data in data.items():
            frame_idx = int(frame_id_str.split("img-")[-1].replace(".png", ""))
            kpt = np.array(frame_data["keypoints"], dtype=np.float32)
            kpt = kpt[:, :2]
            box = tuple(frame_data["box"][:4])
            com = compute_com(kpt)
            torso_len = compute_torso_length(kpt)
            spine_len = compute_spine_length(kpt)
            bf = BRACEFrame(
                frame_idx=frame_idx,
                keypoints=kpt,
                box=box,
                com=com,
                torso_length=torso_len,
                spine_length=spine_len,
            )
            seq.add_frame(bf)

    if manual_root:
        _overlay_manual(manual_root, video_id, seq)

    seq.sort()
    return seq


def compute_com(keypoints: np.ndarray) -> Tuple[float, float]:
    torso_pts = keypoints[TORSO_JOINTS, :2]
    valid = torso_pts[:, 0] > 0
    if not valid.any():
        return (0.0, 0.0)
    return tuple(torso_pts[valid].mean(axis=0))


def compute_torso_length(keypoints: np.ndarray) -> float:
    hip_mid = (
        keypoints[COCO_JOINTS["left_hip"], :2]
        + keypoints[COCO_JOINTS["right_hip"], :2]
    ) / 2.0
    shoulder_mid = (
        keypoints[COCO_JOINTS["left_shoulder"], :2]
        + keypoints[COCO_JOINTS["right_shoulder"], :2]
    ) / 2.0
    return float(np.linalg.norm(hip_mid - shoulder_mid))


def _find_keypoints_dir(dataset_root: str, video_id: str) -> Optional[str]:
    root = Path(dataset_root)
    for year_dir in sorted(root.iterdir()):
        if not year_dir.is_dir():
            continue
        candidate = year_dir / video_id
        if candidate.is_dir():
            return str(candidate)
    return None


def _overlay_manual(manual_root: str, video_id: str, seq: BRACESequence) -> None:
    mpath = Path(manual_root)
    for year_dir in sorted(mpath.iterdir()):
        if not year_dir.is_dir():
            continue
        vdir = year_dir / video_id
        if not vdir.is_dir():
            continue
        for npz_path in sorted(vdir.glob("*.npz")):
            frame_idx = int(npz_path.stem.split("img-")[-1])
            existing = seq.get(frame_idx)
            if existing is None:
                continue
            manual_kpt = np.load(npz_path)["coco_joints2d"][:, :2]
            existing.keypoints[:, :2] = manual_kpt
            existing.com = compute_com(existing.keypoints)
            existing.torso_length = compute_torso_length(existing.keypoints)
