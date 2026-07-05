"""
Global deterministic constants and threshold parameters.
All values derived from OpenSpec PRD Section 2 and 3.
"""

from dataclasses import dataclass, field
from typing import Dict, List

COCO_SHOULDER_L = 5
COCO_SHOULDER_R = 6
COCO_HIP_L = 11
COCO_HIP_R = 12

STATE_TOLERANCE_WINDOWS: Dict[str, float] = {
    "TOPROCK": 45.0,
    "FOOTWORK": 60.0,
    "POWERMOVE": 90.0,
    "TRANSITION": 45.0,
    "FREEZE": 45.0,
}


@dataclass
class SpatialSettings:
    freeze_velocity_threshold: float = 2.0
    freeze_frame_window: int = 5
    stable_drift_px: float = 2.0


@dataclass
class AudioSettings:
    drum_phase_window_ms: float = 45.0
    off_sync_threshold_ms: float = 100.0
    vocal_low_hz: float = 300.0
    vocal_high_hz: float = 3000.0


@dataclass
class ScoringSettings:
    phase_hit_bonus: float = 10.0
    vocal_chop_bonus: float = 8.0
    sync_decay_rate: float = 0.4
    vocabulary_high_threshold: float = 90.0
    wobble_penalty: float = -3.0
    crash_penalty: float = -15.0
    stumble_penalty: float = -8.0
    beat_miss_penalty: float = -2.0
    transition_multiplier: float = 1.5
    go_down_sync_bonus: float = 15.0


@dataclass
class RenderSettings:
    sacred_zone_ratio: float = 0.60
    hud_margin_px: int = 20
    shockwave_growth_factor: float = 0.02
    shockwave_max_opacity_ratio: float = 0.25
    font_family: str = "Helvetica"
    trail_blur_radius: float = 4.0
    trail_history_len: int = 20


@dataclass
class EDGESettings:
    spatial: SpatialSettings = field(default_factory=SpatialSettings)
    audio: AudioSettings = field(default_factory=AudioSettings)
    scoring: ScoringSettings = field(default_factory=ScoringSettings)
    render: RenderSettings = field(default_factory=RenderSettings)

    target_frame_budget_ms: float = 16.67
    mock_video_duration_sec: float = 15.0
    mock_video_fps: float = 30.0
    mock_video_width: int = 1280
    mock_video_height: int = 720
