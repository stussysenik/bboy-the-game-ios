#!/usr/bin/env python3
"""
EDGE: Neuromorphic Event-Driven Geometric Engine
Entry point. Auto-detects BRACE dataset or generates mock video.

Usage:
    python main.py                                    # Auto-detects BRACE or mock
    python main.py --video path/to/video.mp4          # Specific video
    python main.py --brace f4PNzVPs5aY                # BRACE mode by video_id
    python main.py --matrix                           # Wireframe-only (Option C)
    python main.py --generate-only                    # Only generate mock video
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import EDGESettings
from config.colors import HUD_BG_ONYX
from src.engine.ingestion import generate_mock_video
from src.pipeline import run_pipeline

BRACE_ROOT = os.path.join(os.path.dirname(__file__), "data", "brace", "dataset", "dataset")
BRACE_VIDEOS = os.path.join(os.path.dirname(__file__), "data", "brace", "videos")
BRACE_ANNOTATIONS = os.path.join(os.path.dirname(__file__), "data", "brace", "annotations")
ASSETS_VIDEOS = os.path.join(os.path.dirname(__file__), "assets", "videos")
GOLDEN_VIDEO = os.path.join(ASSETS_VIDEOS, "pitch_golden.mp4")
GOLDEN_ID = "N5Qu7t4Mb4I"
GOLDEN_SEQ_IDX = 5
GOLDEN_START_FRAME = 5453


def _find_brace_video(video_id: str) -> str:
    path = os.path.join(BRACE_VIDEOS, f"{video_id}.mp4")
    if os.path.exists(path):
        return path
    path = os.path.join(BRACE_VIDEOS, f"{video_id}.mkv")
    if os.path.exists(path):
        return path
    raise FileNotFoundError(f"Video {video_id} not found in {BRACE_VIDEOS}")


def main():
    settings = EDGESettings()

    args = sys.argv[1:]
    video_path = None
    brace_id = None
    generate_only = False
    is_golden = False
    wireframe_only = False

    i = 0
    while i < len(args):
        if args[i] == "--video" and i + 1 < len(args):
            video_path = args[i + 1]
            i += 2
        elif args[i] == "--brace" and i + 1 < len(args):
            brace_id = args[i + 1]
            video_path = _find_brace_video(brace_id)
            i += 2
        elif args[i] == "--matrix":
            wireframe_only = True
            i += 1
        elif args[i] == "--generate-only":
            generate_only = True
            i += 1
        elif args[i] in ("-h", "--help"):
            print(__doc__)
            return
        else:
            video_path = args[i]
            i += 1

    if video_path is None and not generate_only:
        if os.path.exists(GOLDEN_VIDEO):
            video_path = GOLDEN_VIDEO
            brace_id = GOLDEN_ID
            is_golden = True
            print(f"[EDGE] Auto-detected golden asset: pitch_golden.mp4 ({GOLDEN_ID})")
        elif os.path.isdir(BRACE_ROOT):
            brace_videos = sorted(os.listdir(BRACE_VIDEOS))
            brace_videos = [v for v in brace_videos if v.endswith(".mp4")]
            if brace_videos:
                brace_id = brace_videos[0].replace(".mp4", "")
                video_path = _find_brace_video(brace_id)
                print(f"[EDGE] Auto-detected BRACE video: {brace_id}")
            else:
                video_path = os.path.join(
                    os.path.dirname(__file__), "output", "mock_sequence.mp4"
                )
                if not os.path.exists(video_path):
                    print("[EDGE] No video found. Generating mock sequence...")
                    os.makedirs(os.path.dirname(video_path), exist_ok=True)
                    generate_mock_video(video_path, settings)
        else:
            video_path = os.path.join(
                os.path.dirname(__file__), "output", "mock_sequence.mp4"
            )
            if not os.path.exists(video_path):
                print("[EDGE] No video found. Generating mock sequence...")
                os.makedirs(os.path.dirname(video_path), exist_ok=True)
                generate_mock_video(video_path, settings)

    if generate_only:
        print("[EDGE] Mock generation complete. Exiting.")
        return

    if is_golden:
        brace_root = BRACE_ROOT
        seq_idx = GOLDEN_SEQ_IDX
        start_frame = GOLDEN_START_FRAME
        seg_csv_path = os.path.join(BRACE_ANNOTATIONS, "segments.csv")
        beats_json_path = os.path.join(BRACE_ANNOTATIONS, "audio_beats.json")
    elif brace_id:
        brace_root = BRACE_ROOT
        seq_idx = 0
        start_frame = 0
        seg_csv_path = os.path.join(BRACE_ANNOTATIONS, "segments.csv")
        beats_json_path = os.path.join(BRACE_ANNOTATIONS, "audio_beats.json")
    else:
        brace_root = None
        start_frame = 0
        seq_idx = 0
        seg_csv_path = None
        beats_json_path = None

    run_pipeline(
        video_path, settings,
        brace_root=brace_root, video_id=brace_id,
        sequence_start_frame=start_frame,
        seg_csv_path=seg_csv_path,
        beats_json_path=beats_json_path,
        seq_idx=seq_idx,
        wireframe_only=wireframe_only,
    )


if __name__ == "__main__":
    main()
