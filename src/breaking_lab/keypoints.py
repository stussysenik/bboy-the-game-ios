"""BRACE keypoints: load + normalize.

BRACE ships COCO-17 2D keypoints in original-frame pixel coordinates. To make a
model resolution- and aspect-ratio-independent, normalize every pose into a
canonical skeleton frame: root-center on the hip midpoint, scale by torso length.
After this, 1080p 16:9 source footage and any other aspect ratio collapse to the
same space — aspect ratio becomes a visualization concern only, never a modeling one.

Pure functions over numpy/pandas. No I/O side effects beyond `load_keypoints`.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

# COCO-17 keypoint order (BRACE uses this layout).
COCO_KEYPOINTS: tuple[str, ...] = (
    "nose",
    "left_eye", "right_eye", "left_ear", "right_ear",
    "left_shoulder", "right_shoulder",
    "left_elbow", "right_elbow",
    "left_wrist", "right_wrist",
    "left_hip", "right_hip",
    "left_knee", "right_knee",
    "left_ankle", "right_ankle",
)

_L_HIP, _R_HIP = 11, 12
_L_SHO, _R_SHO = 5, 6


def normalize_pose(xy: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    """Root-center on hip-mid, scale by torso length. Aspect-ratio invariant.

    Args:
        xy: (..., 17, 2) array of pixel coordinates.
        eps: floor on torso length to avoid divide-by-zero on degenerate frames.

    Returns:
        Same-shape array in canonical skeleton space.
    """
    if xy.shape[-2:] != (17, 2):
        raise ValueError(f"expected (..., 17, 2), got {xy.shape}")
    hip_mid = (xy[..., _L_HIP, :] + xy[..., _R_HIP, :]) / 2.0
    sho_mid = (xy[..., _L_SHO, :] + xy[..., _R_SHO, :]) / 2.0
    torso = np.linalg.norm(sho_mid - hip_mid, axis=-1, keepdims=True)
    torso = np.maximum(torso, eps)
    centered = xy - hip_mid[..., None, :]
    return centered / torso[..., None]


def load_keypoints(parquet_dir: str | Path) -> pd.DataFrame:
    """Load all compacted BRACE keypoint parquet shards into one DataFrame.

    Returns an empty frame (with the expected columns) if nothing is downloaded
    yet, so the dashboard boots green before `make fetch` has ever run.
    """
    parquet_dir = Path(parquet_dir)
    cols = ["year", "video_id", "segment", "move", "frame", "keypoints", "box"]
    if not parquet_dir.exists():
        return pd.DataFrame(columns=cols)
    shards = sorted(parquet_dir.glob("*.parquet"))
    if not shards:
        return pd.DataFrame(columns=cols)
    return pd.concat((pd.read_parquet(s) for s in shards), ignore_index=True)
