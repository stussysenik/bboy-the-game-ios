"""
Video ingestion and BRACE dataset loading.
Handles file-based video streams and BRACE annotation format parsing.
"""

import cv2
import numpy as np
import json
import os
from dataclasses import dataclass
from typing import Optional, Dict, Any
from config.settings import EDGESettings


@dataclass
class VideoStream:
    cap: cv2.VideoCapture
    width: int
    height: int
    fps: float
    total_frames: int


def open_video(video_path: str) -> VideoStream:
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video: {video_path}")

    return VideoStream(
        cap=cap,
        width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
        height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
        fps=cap.get(cv2.CAP_PROP_FPS),
        total_frames=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
    )


def read_frame(stream: VideoStream) -> Optional[np.ndarray]:
    ret, frame = stream.cap.read()
    if not ret:
        return None
    return frame


def release_video(stream: VideoStream) -> None:
    stream.cap.release()


def load_brace_annotations(annotation_path: str) -> Dict[str, Any]:
    with open(annotation_path, "r") as f:
        return json.load(f)


def generate_mock_video(
    output_path: str,
    settings: EDGESettings,
    duration_sec: float = 15.0,
    fps: float = 30.0,
    width: int = 1280,
    height: int = 720,
) -> str:
    """
    Generates a synthetic video with a moving silhouette (circle + orbiting limbs)
    to simulate a breakdancer for development/testing without the BRACE dataset.
    """
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    total_frames = int(duration_sec * fps)
    center_x, center_y = width // 2, height // 2
    base_radius = int(height * 0.08)

    for i in range(total_frames):
        frame = np.zeros((height, width, 3), dtype=np.uint8)

        phase = i * 0.15
        floor_phase = i * 0.08

        torso_shift_x = int(np.sin(phase * 0.3) * width * 0.08)
        torso_shift_y = int(np.cos(phase * 0.5) * height * 0.05)
        torso_x = center_x + torso_shift_x
        torso_y = center_y + torso_shift_y

        cv2.circle(frame, (torso_x, torso_y), base_radius, (60, 120, 40), -1)

        head_x = torso_x + int(np.sin(phase * 0.7) * base_radius * 0.3)
        head_y = torso_y - base_radius - 20 + int(np.cos(phase * 0.9) * 5)
        cv2.circle(frame, (head_x, head_y), int(base_radius * 0.45), (50, 100, 150), -1)

        for side, sign in [("right", 1), ("left", -1)]:
            shoulder_x = torso_x + sign * int(base_radius * 1.2 + np.sin(phase * 1.5) * 15)
            shoulder_y = torso_y - int(base_radius * 0.3 + np.cos(phase * 0.8) * 8)
            cv2.circle(frame, (shoulder_x, shoulder_y), int(base_radius * 0.25), (80, 140, 60), -1)

            elbow_x = shoulder_x + sign * int(base_radius * 0.8 + np.sin(phase * 2.0 + np.pi / 3) * 30)
            elbow_y = shoulder_y + int(base_radius * 0.6 + np.cos(phase * 2.0) * 20)
            cv2.circle(frame, (elbow_x, elbow_y), int(base_radius * 0.2), (180, 200, 80), -1)

            wrist_x = elbow_x + sign * int(base_radius * 0.7 + np.sin(phase * 3.0) * 40)
            wrist_y = elbow_y + int(base_radius * 0.5 + np.cos(phase * 3.0) * 35)
            cv2.circle(frame, (wrist_x, wrist_y), int(base_radius * 0.18), (200, 180, 60), -1)

            hip_x = torso_x + sign * int(base_radius * 0.7)
            hip_y = torso_y + int(base_radius * 0.2 + np.cos(phase * 0.6) * 5)
            cv2.circle(frame, (hip_x, hip_y), int(base_radius * 0.25), (70, 130, 50), -1)

            knee_x = hip_x + sign * int(np.sin(phase * 1.2) * 15)
            knee_y = hip_y + int(base_radius * 1.0 + np.cos(phase * 1.3) * 10)
            cv2.circle(frame, (knee_x, knee_y), int(base_radius * 0.22), (150, 180, 70), -1)

            ankle_x = knee_x + sign * int(np.sin(floor_phase * 2.0) * 20)
            ankle_y = knee_y + int(base_radius * 0.9)
            cv2.circle(frame, (ankle_x, ankle_y), int(base_radius * 0.18), (200, 200, 80), -1)

        bpm = 114 + int(np.sin(phase * 0.05) * 20)
        cv2.putText(
            frame, f"BPM: {bpm}", (width - 180, 45),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2,
        )
        cv2.putText(
            frame, f"FRAME: {i:04d}", (width - 180, 75),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1,
        )
        cv2.putText(
            frame, "EDGE MOCK SEQUENCE", (20, 45),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1,
        )

        out.write(frame)

    out.release()
    return output_path
