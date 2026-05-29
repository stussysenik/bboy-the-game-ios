## ADDED Requirements

### Requirement: wall-clock as master time source
The system SHALL use `time.monotonic()` as the absolute master clock. Before the loop, `T_zero = time.monotonic()` SHALL be recorded. Every frame, `elapsed = time.monotonic() - T_zero` SHALL drive all subsystem queries: keypoint index = `int(elapsed * 30.0)`, beat lookup = `abs(beat_ts - elapsed) <= tolerance`, video frame = `elapsed > current_frame_idx / 30.0`.

#### Scenario: Math engine lags behind wall-clock
- **WHEN** the scoring computation takes 22ms instead of the 16.67ms budget
- **THEN** the video subsystem SHALL drop (read but not render) one frame to catch up to `elapsed`; the audio and keypoint queries SHALL remain accurate to the wall-clock

#### Scenario: Audio continues playing on its own thread
- **WHEN** the main loop is blocked on a heavy computation
- **THEN** the audio thread SHALL continue playing independently; when the loop resumes, `elapsed` SHALL reflect actual time passed, and the beat grid SHALL be correctly queried

### Requirement: Audio DAC drift correction
The system SHALL poll the audio playback library's current position via `get_time()` every frame and compute `drift = audio_position - elapsed`. If `|drift| > 10ms`, the beat-matching window SHALL be biased by the drift offset: `effective_beat_ts = beat_ts + drift`. This prevents the beat-kill rings from firing at wall-clock-correct times while the audio snare has not yet hit the speakers.

#### Scenario: DAC lag detected
- **WHEN** the audio DAC lags 30ms behind the wall-clock at second 20 of a 27-second sequence
- **THEN** `effective_beat_ts` SHALL be `beat_ts + 0.030`; a beat originally at 20.000s SHALL be queried at 20.030s

#### Scenario: DAC drift within tolerance
- **WHEN** `|drift| <= 10ms`
- **THEN** no bias SHALL be applied; the raw `beat_ts` is used directly

### Requirement: Pre-seek phase before wall-clock ignition
Before entering the main loop, the system SHALL seek the video to the sequence start frame using OpenCV `CAP_PROP_POS_FRAMES` and slice the audio track to start at `start_frame / 30.0` seconds. Audio playback SHALL begin in a background thread. Only after audio playback has started SHALL `T_zero = time.monotonic()` be recorded and the main loop begun.

#### Scenario: Sequence N5Qu7t4Mb4I.5 starts at frame 5453
- **WHEN** the ingestion module loads sequence N5Qu7t4Mb4I.5
- **THEN** the video SHALL seek to frame 5453, audio SHALL be sliced to start at 5453/30.0 = 181.767s, and `T_zero` SHALL be recorded after the audio thread begins playback

### Requirement: Video frame drop to maintain sync
When the wall-clock has advanced beyond the expected video frame time (`elapsed > current_frame_idx / 30.0 + dt_tolerance`), the system SHALL read the next frame from OpenCV but skip rendering, repeating until `current_frame_idx / 30.0 >= elapsed - dt_tolerance`. Keypoint and audio queries SHALL NOT be affected by frame drops.

#### Scenario: Two consecutive heavy frames cause a drop
- **WHEN** frames N and N+1 each take 20ms to process (40ms total vs 33.33ms budget)
- **THEN** frame N+2 SHALL be read but not rendered; the keypoint for the actual elapsed time SHALL still be queried correctly
