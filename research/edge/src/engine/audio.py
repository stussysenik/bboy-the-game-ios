"""
Audio DSP pipeline: Multi-band frequency splitting, beat tracking, phase alignment.
OpenSpec PRD Section 2.2: Temporal Audio Alignment Matrix.
"""

import json
import os
import numpy as np
import librosa
from dataclasses import dataclass, field
from typing import Optional, Tuple


@dataclass
class AudioEnvelope:
    beat_times_sec: np.ndarray = field(default_factory=lambda: np.array([]))
    onset_envelope: np.ndarray = field(default_factory=lambda: np.array([]))
    onset_times_sec: np.ndarray = field(default_factory=lambda: np.array([]))
    tempo_bpm: float = 120.0
    sample_rate: int = 44100
    beats_confidence: float = 0.0

    def is_drum_transient(self, timestamp_sec: float, window_ms: float = 45.0) -> bool:
        window_sec = window_ms / 1000.0
        for bt in self.beat_times_sec:
            if abs(timestamp_sec - bt) < window_sec:
                return True
        return False

    def vocal_activity(self, timestamp_sec: float) -> float:
        if len(self.onset_envelope) == 0:
            return 0.0
        idx = int(timestamp_sec * self.sample_rate / 512)
        idx = min(idx, len(self.onset_envelope) - 1)
        idx = max(idx, 0)
        return float(self.onset_envelope[idx])


def _synthetic_envelope(duration_sec: float = 15.0, bpm: float = 114.0) -> AudioEnvelope:
    beat_interval = 60.0 / bpm
    beat_count = int(duration_sec / beat_interval)
    beat_times = np.array([i * beat_interval for i in range(beat_count)])

    sr = 22050
    hop_length = 512
    onset_length = int(duration_sec * sr / hop_length)
    onset_env = np.zeros(onset_length, dtype=np.float32)
    for bt in beat_times:
        idx = int(bt * sr / hop_length)
        idx = min(idx, onset_length - 1)
        onset_env[idx] = 1.0

    for i in range(1, onset_length):
        onset_env[i] = max(onset_env[i], onset_env[i - 1] * 0.85)

    return AudioEnvelope(
        beat_times_sec=beat_times,
        onset_envelope=onset_env,
        onset_times_sec=librosa.times_like(onset_env, sr=sr),
        tempo_bpm=bpm,
        sample_rate=sr,
    )


def extract_audio_envelope(
    video_path: str,
    beats_json_path: Optional[str] = None,
    sequence_uid: Optional[str] = None,
) -> AudioEnvelope:
    try:
        y, sr = librosa.load(video_path, sr=None, mono=True)
        y_percussive, _ = librosa.effects.hpss(y)
        tempo, beat_frames = librosa.beat.beat_track(y=y_percussive, sr=sr)
        beat_times = librosa.frames_to_time(beat_frames, sr=sr)
        onset_env = librosa.onset.onset_strength(y=y_percussive, sr=sr)

        envelope = AudioEnvelope(
            beat_times_sec=beat_times,
            onset_envelope=onset_env,
            onset_times_sec=librosa.times_like(onset_env, sr=sr),
            tempo_bpm=float(tempo),
            sample_rate=sr,
        )

        envelope.beats_confidence = _load_pre_flight_beats(
            beats_json_path, sequence_uid, envelope
        )
        return envelope
    except Exception as e:
        print(f"  [AUDIO] Cannot extract audio from video ({e})")
        print("  [AUDIO] Using synthetic 114 BPM beat grid as fallback.")
        return _synthetic_envelope()


def _load_pre_flight_beats(
    json_path: Optional[str],
    sequence_uid: Optional[str],
    envelope: AudioEnvelope,
) -> float:
    if json_path is None or sequence_uid is None:
        return 0.0
    if not os.path.exists(json_path):
        return 0.0
    with open(json_path) as f:
        data = json.load(f)
    entry = data.get(sequence_uid)
    if entry is None:
        return 0.0
    confidence = float(entry.get("beats_confidence", 0.0))
    if confidence >= 1.5:
        beats_sec = np.array(entry.get("beats_sec", []), dtype=np.float64)
        envelope.beat_times_sec = beats_sec
        envelope.tempo_bpm = float(entry.get("bpm", envelope.tempo_bpm))
        print(f"  [AUDIO] Loaded {len(beats_sec)} pre-flight beats (confidence={confidence:.2f})")
    return confidence


def pre_flight_beat_extraction(
    video_path: str,
    beats_json_path: str,
    sequence_uid: str,
    start_time_sec: float = 0.0,
    duration: Optional[float] = None,
) -> Tuple[AudioEnvelope, str]:
    bound = ""
    if os.path.exists(beats_json_path):
        with open(beats_json_path) as f:
            data = json.load(f)
        if sequence_uid in data and data[sequence_uid].get("beats_confidence", 0.0) >= 1.5:
            print(f"  [AUDIO] Pre-flight beats found for {sequence_uid}, skipping extraction.")
            return extract_audio_envelope(video_path, beats_json_path, sequence_uid), ""

    print("  [AUDIO] Calibrating Telemetry... (pre-flight beat extraction)")
    try:
        y, sr = librosa.load(video_path, sr=None, offset=start_time_sec, duration=duration, mono=True)
        _, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
        beat_times = librosa.frames_to_time(beat_frames, sr=sr)

        envelope = extract_audio_envelope(video_path, beats_json_path, sequence_uid)
        envelope.beat_times_sec = np.array(beat_times, dtype=np.float64)
        print(f"  [AUDIO] Extracted {len(beat_times)} beats via pre-flight librosa.")
        return envelope, ""
    except Exception as e:
        print(f"  [AUDIO] Pre-flight extraction failed: {e}")
        bound = "Calibrating Telemetry..."
        return extract_audio_envelope(video_path), bound
