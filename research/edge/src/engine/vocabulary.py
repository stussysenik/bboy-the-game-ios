"""
Vocabulary State Machine: Parses BRACE segments.csv, builds per-frame state maps,
and injects TRANSITION states for unlabeled gaps.
OpenSpec: vocabulary-state-machine spec.
"""

import csv
from enum import Enum
from dataclasses import dataclass
from typing import Dict, List, Optional


class VocabularyState(Enum):
    TOPROCK = "toprock"
    POWERMOVE = "powermove"
    FOOTWORK = "footwork"
    TRANSITION = "transition"
    FREEZE = "freeze"


@dataclass
class Segment:
    video_id: str
    seq_idx: int
    start_frame: int
    end_frame: int
    dance_type: str


def load_segments(csv_path: str, video_id: str, seq_idx: int) -> List[Segment]:
    segments = []
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            vid = row["video_id"]
            sid = int(row["seq_idx"])
            if vid != video_id or sid != seq_idx:
                continue
            segments.append(Segment(
                video_id=vid,
                seq_idx=sid,
                start_frame=int(row["start_frame"]),
                end_frame=int(row["end_frame"]),
                dance_type=row["dance_type"],
            ))
    return sorted(segments, key=lambda s: s.start_frame)


DANCE_TYPE_MAP: Dict[str, VocabularyState] = {
    "toprock": VocabularyState.TOPROCK,
    "powermove": VocabularyState.POWERMOVE,
    "footwork": VocabularyState.FOOTWORK,
}


def build_state_map(
    segments: List[Segment],
    seq_start_frame: int,
    gap_threshold: int = 5,
) -> Dict[int, VocabularyState]:
    state_map: Dict[int, VocabularyState] = {}
    if not segments:
        return state_map

    for seg in segments:
        state = DANCE_TYPE_MAP.get(seg.dance_type, VocabularyState.TRANSITION)
        for f in range(seg.start_frame, seg.end_frame + 1):
            state_map[f] = state

    sorted_segments = sorted(segments, key=lambda s: s.start_frame)
    for i in range(len(sorted_segments) - 1):
        seg_a = sorted_segments[i]
        seg_b = sorted_segments[i + 1]
        gap_start = seg_a.end_frame + 1
        gap_end = seg_b.start_frame - 1
        gap_size = gap_end - gap_start + 1
        if gap_size <= 0:
            continue
        state_a = DANCE_TYPE_MAP.get(seg_a.dance_type, VocabularyState.TRANSITION)
        for f in range(gap_start, gap_end + 1):
            if gap_size <= gap_threshold:
                state_map[f] = state_a
            else:
                state_map[f] = VocabularyState.TRANSITION

    return state_map


def get_state(frame_id: int, state_map: Dict[int, VocabularyState]) -> VocabularyState:
    return state_map.get(frame_id, VocabularyState.TRANSITION)
