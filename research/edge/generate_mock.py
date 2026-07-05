#!/usr/bin/env python3
"""
Standalone mock sequence generator.
Creates a synthetic breakdance video with animated body parts for development.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import EDGESettings
from src.engine.ingestion import generate_mock_video


def main():
    settings = EDGESettings()
    output_path = os.path.join(
        os.path.dirname(__file__), "output", "mock_sequence.mp4"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    print(f"Generating {settings.mock_video_duration_sec}s mock video...")
    path = generate_mock_video(output_path, settings)
    print(f"Done: {path}")


if __name__ == "__main__":
    main()
