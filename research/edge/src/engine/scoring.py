"""
Friction Engine V2: Three orthogonal accumulators (EXEC, SYNC, VARIETY)
with state-specific tolerance windows, flaw detection, and velocity-based freeze events.
OpenSpec: friction-engine spec.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import numpy as np
from config.settings import ScoringSettings


@dataclass
class FrictionScores:
    exec_body: float = 100.0
    sync_soul: float = 50.0
    variety_mind: float = 0.0
    sync_disabled: bool = False
    prev_velocities: List[float] = field(default_factory=list)
    prev_com_y: List[float] = field(default_factory=list)
    state_history: List[str] = field(default_factory=list)
    wobble_frames: int = 0
    active_events: List[Tuple[str, float]] = field(default_factory=list)

    def to_dict(self):
        return {
            "body_execution": self.exec_body,
            "soul_musicality": self.sync_soul,
            "mind_vocabulary": self.variety_mind,
        }


def evaluate_exec(
    velocity: float,
    state: str,
    beat_flag: bool,
    com_y: float,
    prev_velocities: List[float],
    prev_com_y: List[float],
    wobble_frames: int,
    settings: ScoringSettings,
) -> Tuple[float, float, int]:
    penalty = 0.0

    if state != "TRANSITION" and velocity < 2.0 and not beat_flag:
        wobble_frames += 1
        if wobble_frames > 5:
            penalty += settings.wobble_penalty
    else:
        wobble_frames = 0

    if len(prev_velocities) >= 10:
        trailing_mean = np.mean(prev_velocities[-10:])
        if velocity > 3.0 * trailing_mean and not beat_flag:
            penalty += settings.crash_penalty

    if len(prev_com_y) >= 2 and state in ("FOOTWORK", "TOPROCK"):
        vy = abs(com_y - prev_com_y[-1])
        vy_prev = abs(prev_com_y[-1] - prev_com_y[-2]) if len(prev_com_y) >= 2 else 0.0
        accel = abs(vy - vy_prev)
        if accel > 2000.0:
            penalty += settings.stumble_penalty

    prev_velocities.append(velocity)
    if len(prev_velocities) > 30:
        prev_velocities = prev_velocities[-30:]

    prev_com_y.append(com_y)
    if len(prev_com_y) > 10:
        prev_com_y = prev_com_y[-10:]

    return penalty, velocity, wobble_frames


def evaluate_sync(
    velocity: float,
    state: str,
    beat_flag: bool,
    beat_ts: float,
    elapsed: float,
    tolerance_windows: Dict[str, float],
    events: List[Tuple[str, float]],
    settings: ScoringSettings,
) -> Tuple[float, List[Tuple[str, float]]]:
    bonus = 0.0
    new_events: List[Tuple[str, float]] = []

    tolerance = tolerance_windows.get(state.upper(), 45.0) / 1000.0
    if beat_flag and abs(beat_ts - elapsed) <= tolerance:
        if velocity < 2.0:
            bonus += settings.phase_hit_bonus
            new_events.append(("PerfectFreeze", 1))
        else:
            bonus += settings.vocal_chop_bonus
            new_events.append(("VocalChop", 2))
    elif beat_flag:
        bonus += settings.beat_miss_penalty
        new_events.append(("BeatMiss", 3))

    return bonus, new_events


def evaluate_variety(
    state: str,
    state_history: List[str],
    total_frames: int,
    settings: ScoringSettings,
) -> Tuple[float, List[str]]:
    state_history.append(state)
    unique = len(set(s for s in state_history if s != "TRANSITION" and s != "FREEZE"))
    variety = (unique / max(total_frames, 1)) * 100.0
    return variety, state_history


def evaluate_godown_impact(
    impact_velocity: float,
    beat_ts: float,
    elapsed: float,
    settings: ScoringSettings,
) -> float:
    tolerance = 0.045
    if abs(beat_ts - elapsed) <= tolerance:
        return settings.go_down_sync_bonus
    return 0.0
