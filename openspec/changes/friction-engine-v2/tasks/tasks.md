# Tasks: Friction Engine V2

## Dependencies
```
T1 (config) ──┬── T2 (spine COCO) ── T5 (friction engine)
              ├── T3 (state machine) ──── T4 (spline/gaps) ──┘
              ├── T7 (wall-clock) ─── T8 (golden asset)
              └── T6 (visual dispatch) ── T9 (audio fallback)
```

---

### T1: Config & Constants Update
**File:** `config/settings.py`
- Add COCO joint index constants (SHOULDER_L=5, SHOULDER_R=6, HIP_L=11, HIP_R=12)
- Add state-specific tolerance windows dict: `{TOPROCK: 45, FOOTWORK: 60, POWERMOVE: 90, FREEZE: 45, TRANSITION: 45}`
- Add visual event durations and opacity curves per dispatch table
- Add `ScoringSettings` extras: `wobble_penalty=-3.0, crash_penalty=-15.0, stumble_penalty=-8.0, beat_miss_penalty=-2.0, transition_multiplier=1.5`
- Keep all existing defaults; new fields are additive
- **LOC target:** ~25

### T2: Spine-Length Normalization
**Files:** `src/engine/spatial.py`, `src/engine/brace_loader.py`
- Add `compute_spine_length(kps: list) -> float` using COCO indices 5,6,11,12
- Add `compute_com_spine_norm(kps: list, spine_len: float) -> tuple[float,float]`
- Replace contour-based `compute_velocity_scalar` call pattern with spine-normalized CoM
- In `brace_loader.py`: strip confidence from keypoints (keep only `[x,y]`), strip 5th element from box
- Fallback to box-height normalization when hip joints are missing
- **LOC target:** ~35

### T3: Vocabulary State Machine
**New file:** `src/engine/vocabulary.py`
- `class VocabularyState(Enum)`: TOPROCK, POWERMOVE, FOOTWORK, TRANSITION, FREEZE
- `load_segments(csv_path, video_id, seq_idx) -> list[Segment]`: parse segments.csv
- `build_state_map(segments, seq_start_frame, gap_threshold=5) -> dict[int, VocabularyState]`: produce frame→state mapping with TRANSITION injection
- `get_state(frame_id, state_map) -> VocabularyState`: O(1) lookup
- **LOC target:** ~50

### T4: Transition Interpolation & Gap Handling
**New file:** `src/engine/interpolation.py`
- `spline_bridge(box_a, box_b, n_frames) -> list[list[float]]`: cubic spline on `[x,y,w,h]`
- `alpha_fade_schedule(frame_idx, gap_start, n_fade=3) -> float`: returns opacity 1.0→0.0
- `back_calc_impulse(kps_3frames, prev_velocity, dt) -> float`: ΔV/Δt from first 3 real frames
- Integrate into pipeline: skeleton fade during TRANSITION, spline box, scoring suspended
- **LOC target:** ~40

### T5: Friction Engine V2
**File:** `src/engine/scoring.py` (rewrite)
- Replace `evaluate_body/soul/mind` with independent accumulator functions
- `evaluate_exec(velocity, state, beat_flag, prev_velocities, settings) -> float`: Wobble/Crash/Stumble detection
- `evaluate_sync(velocity, state, beat_flag, beat_ts, elapsed, settings) -> float`: exponential decay + phase hit bonuses with state-specific tolerance windows
- `evaluate_variety(state_history, total_frames, settings) -> float`: unique states / total frames
- Beat confidence gate: disable Sync if `beats_confidence < 1.5`
- **LOC target:** ~70

### T6: Visual Event Dispatch Table
**Files:** `src/render/overlays.py`, `src/pipeline.py`
- `class VisualEvent`: priority, elements, scale, opacity_curve, duration_frames
- `DISPATCH_TABLE: dict[str, VisualEvent]`: PerfectFreeze, Crash, GoDown, Stumble, Wobble
- `resolve_visual_conflicts(active_events) -> list[VisualEvent]`: priority suppression
- Z-stack rendering order in pipeline: floor → trails/box → axis → HUD
- State-driven box visuals: TOPROCK relaxed, FOOTWORK floor-anchored, POWERMOVE widened+trails, TRANSITION transparent
- **LOC target:** ~60

### T7: Wall-Clock Master Loop
**File:** `src/pipeline.py`
- Replace `timestamp = frame_id / fps` with `time.monotonic() - T_zero`
- Add pre-seek phase: video seek to `start_frame`, audio slice to `start_frame / 30.0`
- Add audio DAC drift correction: poll `get_time()`, bias beat window by drift
- Add frame drop logic: if `elapsed > frame_idx/30.0 + (1/30.0)`, read but skip render
- Skeleton and beat queries use `int(elapsed * 30.0)`, decoupled from video frame index
- Keep existing OpenCV display loop; wall-clock threads through `step()` timestamps
- **LOC target:** ~40

### T8: Golden Sequence Integration
**Files:** `main.py`, `src/pipeline.py`
- Auto-detect `assets/videos/pitch_golden.mp4` as default video when available
- Wire BRACE loader path to `N5Qu7t4Mb4I` dataset directory
- Add option C: if video file missing, set Skia background to Onyx `#0D0D11`, render skeleton-only Wireframe Matrix
- **LOC target:** ~15

### T9: Pre-Flight Audio Fallback
**File:** `src/engine/audio.py`
- Before `T_zero`: check `audio_beats.json` for active sequence
- If missing: run `librosa.beat.beat_track(y, sr)` on sliced audio, inject into same beat array structure
- If `beats_confidence < 1.5`: disable Soul accumulator for sequence
- Render "Calibrating Telemetry..." overlay during extraction (T6 integration)
- **LOC target:** ~25
