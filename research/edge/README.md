# EDGE — Neuromorphic Event-Driven Geometric Engine

Real-time breakdancing biomechanical analysis and visualisation engine powered by the [BRACE dataset](https://www.qualcomm.com/developer/software/brace-dataset). EDGE ingests competition footage, overlays COCO skeleton tracking, live-scores dancer execution against audio beat grids, and renders a cyberpunk HUD composite — all in a single deterministic frame loop.

```
python main.py
```

## The Pitch: Biomechanics over Heuristics

Traditional dance analysis relies on subjective judging or heavy, non-deterministic AI models that "guess" states. EDGE takes a different path: **Deterministic Biomechanical Analysis**. 

By treating the dancer as a kinematic chain and using the human spine as a biological invariant (a "meter stick"), EDGE provides uncheatable, physics-based scoring. It’s not about what the move *looks* like; it’s about the **Geometry of the Dance**.

## How it Works (The "Actual Math")

### 1. The Biomechanical Backbone
Instead of running jittery live inference, EDGE consumes high-fidelity, human-corrected COCO keypoints from the BRACE dataset. This ensures that our "Source of Truth" is stable, allowing the engine to focus 100% of compute on physics:
- **Spine-Normalization:** All pixel coordinates are normalized by the dancer's spine length. This makes the engine **Camera Agnostic** — velocity is measured in "spine-lengths per second," not pixels.
- **Center of Mass (CoM):** Calculated as the centroid of the torso (shoulders + hips), providing a stable anchor for balance analysis.

### 2. Friction Engine V2
Three independent, orthogonal accumulators drive the scoring:
- **EXEC (Body Execution):** Penalises "wobble" (sub-freeze velocity drift) and "crashes" (3× velocity spikes off-trailing-mean) using classical mechanics.
- **SYNC (Soul Musicality):** Cross-references CoM velocity spikes against a **Librosa Beat Grid**. A "Perfect Hit" is defined as a velocity spike or freeze within a 45ms window of a drum transient.
- **VARIETY (Mind Vocabulary):** Tracks unique state transitions across the sequence lifetime.

### 3. Cyberpunk HUD Rendering
EDGE uses a zero-copy **Skia/OpenCV pipeline**. The HUD isn't just an overlay; it's an analytical layer physically bound to the dancer's skeleton with glow effects, analytical line weights, and real-time event dispatching.

## Overview

EDGE processes breakdancing videos through a zero-copy Skia/OpenCV pipeline, producing frame-by-frame composites with skeleton wireframes, vocabulary state labels, friction scoring, and audio-reactive visual effects. Designed for sports analytics, performance review, and broadcast augmentation.

### What you see

| Layer | Description |
|-------|-------------|
| **COCO skeleton wireframe** | 17-joint keypoint overlay (cyan = standard, amber = powermove) |
| **Vocabulary state box** | Per-frame dance type: TOPROCK, FOOTWORK, POWERMOVE, FREEZE, TRANSITION |
| **Friction scores (HUD)** | Three orthogonal accumulators: EXEC (body), SYNC (soul), VARIETY (mind) |
| **Balance axis + floor plane** | Center-of-mass orthographic projection with footwork grid |
| **Limb motion trails** | Wrist and ankle history arcs with exponential decay |
| **Shockwave rings** | Expanding neon pulses on beat hits, freezes, and go-downs |
| **Event dispatch panel** | Live visual event queue with Z-stack priority resolution |

## Architecture

```
main.py                          Entry point, argument parser
├── config/
│   ├── settings.py              Global constants, threshold dataclasses
│   └── colors.py                Cyberpunk HUD colour palette
├── src/
│   ├── engine/
│   │   ├── ingestion.py         Video I/O, BRACE annotation loading, mock generation
│   │   ├── audio.py             Librosa beat grid extraction with pre-flight fallback
│   │   ├── spatial.py           Pose state, motion contours, CoM, limb history
│   │   ├── scoring.py           Friction Engine: EXEC/SYNC/VARIETY accumulators
│   │   ├── vocabulary.py        Dance type state machine with TRANSITION gaps
│   │   ├── interpolation.py     Cubic spline bridging for unlabeled segment gaps
│   │   └── brace_loader.py      BRACE keypoint parser (FPS/box/joints2d/spine)
│   ├── render/
│   │   ├── canvas.py            Zero-copy Skia surface over OpenCV BGRA buffer
│   │   ├── hud.py               Top bar, dancer score panels
│   │   └── overlays.py          Skeleton, balance axis, trails, shockwaves, dispatch
│   └── pipeline.py              Monolith execution loop, frame-step logic
└── output/                      Rendered frames and videos (gitignored)
```

### Data flow

```
Video ──→ Ingestion ──→ Spatial Analysis ──→ Friction Scoring ──→ Render ──→ Composite
  │              │              │                    │                 │
  │         Audio Envelope   BRACE Keypoints    Vocabulary State     Skia Canvas
  │         (Librosa beat     (COCO skeleton     (segment lookup      (zero-copy
  │          grid)             positions)         per frame)           BGRA buffer)
  │                                                                    │
  └────────────────────────────────────────────────────────────────────┘
```

### Friction Engine V2

Three independent scoring accumulators replace naive velocity thresholds:

- **EXEC (Body Execution)** — penalises wobble (sub-freeze velocity drift for >5 frames), crash (3× velocity spike off-trailing-mean), and stumble (vertical acceleration >2000 px/s²). Starts at 100, decays with flaws.
- **SYNC (Soul Musicality)** — rewards beat-synchronised actions with state-specific tolerance windows (45ms TOPROCK, 60ms FOOTWORK, 90ms POWERMOVE). "PerfectFreeze" on sub-threshold-velocity beat hits. "VocalChop" on high-velocity beat hits. Decays naturally at 40%/frame.
- **VARIETY (Mind Vocabulary)** — tracks unique state transitions across the sequence lifetime.

### Wall-clock master loop

All timing is driven by `time.monotonic()` — not `frame_id / fps`. This prevents drift on variable frame rates and enables real-time playback with frame-drop compensation. Audio-to-video DAC drift is continuously corrected (resyncs when offset exceeds 10ms).

## BRACE Dataset

EDGE uses the [BRACE (Breakdancing Robot Action and Choreography Evaluation)](https://www.qualcomm.com/developer/software/brace-dataset) dataset. The golden test asset is `N5Qu7t4Mb4I.5` — Hong 10's iconic set from Red Bull BC One 2013 World Final.

**Dataset layout** (not included in this repo — gitignored under `data/`):

```
data/brace/
├── dataset/dataset/
│   ├── 2011/                  # BC One 2011 competitors
│   │   ├── 3rIk56dcBTM/
│   │   ├── A_KxOaDHi6o/
│   │   └── ...
│   └── 2013/                  # BC One 2013 competitors
│       ├── N5Qu7t4Mb4I/       # Golden asset: Hong 10
│       ├── -mT5x-j_TpI/
│       └── ...
├── annotations/
│   ├── segments.csv           # Per-frame dance type labels
│   ├── sequences.csv          # Sequence boundary metadata
│   └── audio_beats.json       # Pre-flight beat grids per sequence
└── videos/
    ├── N5Qu7t4Mb4I.mp4
    └── ...
```

## Quick Start

### Requirements

- Python 3.10+
- macOS / Linux (Windows untested)

```bash
pip install -r requirements.txt
```

### Dependencies

| Package | Purpose |
|---------|---------|
| `opencv-python >= 4.8` | Video I/O, mock generation |
| `numpy >= 1.24` | Array operations |
| `librosa >= 0.10` | Audio beat grid extraction |
| `skia-python >= 144` | Hardware-accelerated 2D rendering |
| `scipy >= 1.10` | Cubic spline interpolation |

### Run with BRACE dataset

```bash
# Auto-detects golden asset if present
python main.py

# Specific BRACE sequence by video ID
python main.py --brace N5Qu7t4Mb4I

# Wireframe-only mode (Option C — Onyx canvas, no video)
python main.py --matrix
```

### Run without dataset (mock mode)

If no BRACE videos are found, EDGE auto-generates a synthetic 15-second mock video with a procedurally animated silhouette and a 114 BPM beat grid:

```bash
python main.py
# Falls back to: output/mock_sequence.mp4

# Or generate mock explicitly:
python main.py --generate-only
```

### Render to file

```bash
python render_video.py
# Writes output/edge_render.mp4 (300 frames from golden asset)
```

### Validate

```bash
bash repro.sh
# 5-stage validation: deps, imports, mock gen, Skia canvas, pipeline frames
```

## Controls (live window)

| Key | Action |
|-----|--------|
| `q` | Quit |
| `Space` | Pause / Resume |
| `n` / `→` | Step forward one frame (while paused) |

## OpenSpec

This project follows [OpenSpec](https://github.com/anomalyco/openspec) for spec-driven development. All feature work is tracked in `openspec/changes/`:

- **friction-engine-v2**: Scoring engine, vocabulary state machine, transition interpolation, visual dispatch, wall-clock master, audio fallback

## License

MIT

## Acknowledgements

- [BRACE Dataset](https://www.qualcomm.com/developer/software/brace-dataset) by Qualcomm AI Research
- Hong 10 (Kim Hong-Yul) — golden asset performance
- Red Bull BC One 2013 World Final
