## ADDED Requirements

### Requirement: Pre-flight librosa beat extraction
If the ingestion module queries `audio_beats.json` for the active sequence and finds no entry, the system SHALL perform a blocking pre-flight beat extraction using `librosa.beat.beat_track` on the sliced audio segment. The extraction SHALL occur before `T_zero` is recorded, during a "Calibrating Telemetry..." loading screen. The output array of beat timestamps SHALL be injected into the same data structure as `audio_beats.json` entries.

#### Scenario: Sequence with no audio_beats.json coverage
- **WHEN** `audio_beats.json` contains no entry for the active sequence UID
- **THEN** librosa SHALL extract BPM and beat timestamps from the local MP4 audio track; the extraction SHALL complete within 2 seconds on an M1 Max

#### Scenario: Sequence with existing audio_beats.json coverage
- **WHEN** `audio_beats.json` contains a valid entry with `beats_confidence >= 1.5` for the active sequence
- **THEN** the librosa extraction SHALL be skipped entirely; the pre-existing beats are used directly

### Requirement: Loading screen during extraction
While the pre-flight extraction runs, the system SHALL render a static "Calibrating Telemetry..." overlay on the Onyx (`#0D0D11`) canvas. The main video loop SHALL NOT begin until extraction is complete and the beat array is populated.

#### Scenario: User sees loading screen
- **WHEN** librosa extraction takes 1.2 seconds
- **THEN** the canvas SHALL display the loading overlay for 1.2 seconds, then immediately begin the main loop with populated beat data

### Requirement: Audio features zip exclusion for MVP
The `audio_features.zip` (167 MB) containing Mel-spectrograms and continuous MFCC tensors SHALL be excluded from the MVP ingestion pipeline. These are neural network training data, not discrete beat triggers for a deterministic logic engine.

#### Scenario: audio_features.zip present but ignored
- **WHEN** a future developer places extracted `.npy` files from `audio_features.zip` in the data directory
- **THEN** the ingestion module SHALL ignore them; only `audio_beats.json` and pre-flight librosa output are consulted for beat data
