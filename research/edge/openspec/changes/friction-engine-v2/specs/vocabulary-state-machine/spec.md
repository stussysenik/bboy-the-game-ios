## ADDED Requirements

### Requirement: Frame-to-state mapping from segments.csv
The system SHALL parse `segments.csv` to build a per-frame vocabulary state mapping for the active sequence. Each segment SHALL map its `[start_frame, end_frame]` range to its `dance_type` label. The state machine SHALL emit one of: `TOPROCK`, `POWERMOVE`, `FOOTWORK`.

#### Scenario: Toprock segment parsed
- **WHEN** segments.csv contains `video_id=N5Qu7t4Mb4I, seq_idx=5, start_frame=5453, end_frame=5507, dance_type=toprock`
- **THEN** frames 5453 through 5507 (inclusive) SHALL emit `S_t = TOPROCK`

#### Scenario: Frame within segment boundary
- **WHEN** the wall-clock loop requests frame 5500 for sequence N5Qu7t4Mb4I.5
- **THEN** the state machine SHALL return `S_t = TOPROCK` (within 5453-5507)

### Requirement: TRANSITION state injection for unlabeled gaps
The system SHALL inject a synthetic `TRANSITION` state for any temporal gap between consecutive segments exceeding 5 frames. For gaps of 5 frames or fewer, the system SHALL extend the preceding state.

#### Scenario: Gap exceeds 5 frames
- **WHEN** segment A ends at frame 5935 and segment B starts at frame 5951 (gap = 16 frames)
- **THEN** frames 5936 through 5950 SHALL emit `S_t = TRANSITION`

#### Scenario: Gap is 4 frames or fewer
- **WHEN** segment A ends at frame 5507 and segment B starts at frame 5511 (gap = 4 frames)
- **THEN** frames 5508 through 5510 SHALL emit `S_t = TOPROCK` (extending the preceding state)

### Requirement: Velocity-based FREEZE detection
Since the BRACE dataset contains no `freeze` labels, the system SHALL detect freezes from Lens 1 velocity data. When `V_t < freeze_velocity_threshold` (2.0) for `freeze_frame_window` (5) consecutive frames while `B_t = 1` (on a downbeat), the Friction Engine SHALL emit a Perfect Freeze event. This SHALL NOT set `S_t = FREEZE` — freeze is an event, not a state, and the underlying `S_t` from the segment/transition logic SHALL remain unchanged.

#### Scenario: Perfect freeze on a downbeat
- **WHEN** `V_t < 2.0` for 5 consecutive frames AND a beat onset fires within 45ms
- **THEN** the system SHALL trigger a Priority 1 Perfect Freeze event with +10.0 to the SYNC accumulator

#### Scenario: Static pause not on a beat
- **WHEN** `V_t < 2.0` for 5 consecutive frames BUT no beat onset is within 45ms
- **THEN** no Perfect Freeze event SHALL fire; the dancer is merely pausing, not freezing on a musical hit
