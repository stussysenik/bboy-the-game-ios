#!/usr/bin/env python3
"""Render EDGE pipeline output to video file for viewing."""

import sys, os, time, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import EDGESettings
from src.pipeline import EDGEPipeline

SETTINGS = EDGESettings()

pipeline = EDGEPipeline(
    "assets/videos/pitch_golden.mp4", SETTINGS,
    brace_root="data/brace/dataset/dataset",
    video_id="N5Qu7t4Mb4I",
    sequence_start_frame=5453,
    seg_csv_path="data/brace/annotations/segments.csv",
    beats_json_path="data/brace/annotations/audio_beats.json",
    seq_idx=5,
    wireframe_only=False,
)

fourcc = cv2.VideoWriter_fourcc(*"mp4v")
out = cv2.VideoWriter(
    "output/edge_render.mp4", fourcc, 30.0,
    (pipeline.video.width, pipeline.video.height),
)

pipeline.T_zero = time.monotonic()
frame_count = 0
MAX_FRAMES = 300

while frame_count < MAX_FRAMES:
    frame = pipeline.video.cap.read()[1]
    if frame is None:
        break
    elapsed = time.monotonic() - pipeline.T_zero
    output = pipeline.step(frame, elapsed, frame_count)
    out.write(output)
    frame_count += 1
    if frame_count % 30 == 0:
        print(f"  Rendered {frame_count} frames...")

pipeline.video.cap.release()
out.release()
print(f"Done. {frame_count} frames written to output/edge_render.mp4")
