## ADDED Requirements

### Requirement: Three independent accumulators
The scoring system SHALL maintain three strictly orthogonal accumulators that never cross-contaminate signals: EXEC (Body/Tech), SYNC (Soul/Musicality), and VARIETY (Mind/Vocabulary). EXEC starts at 100.0 and decays via penalties only. SYNC starts at 50.0 with exponential decay and additive bonuses. VARIETY starts at 0.0 and accumulates by state exposure.

#### Scenario: Powermove velocity does not change Mind score
- **WHEN** the dancer executes a powermove with high velocity and VARIETY = 45.0
- **THEN** VARIETY SHALL remain 45.0; powermove kinematics do not affect vocabulary scoring

#### Scenario: Beat hit does not change Body score
- **WHEN** a Perfect Freeze triggers and awards +10.0 to SYNC
- **THEN** EXEC SHALL remain unchanged; musicality bonuses do not affect execution scoring

### Requirement: Body (EXEC) accumulator with flaw detectors
The EXEC accumulator SHALL start at 100.0 and only decrease via flaw detection. Wobble detection: `V_t < 2.0` while `S_t != TRANSITION` for > 5 frames → -3.0/frame. Crash detection: `V_t > 3.0 * mean(V_{t-10..t})` AND `B_t = 0` → -15.0 instant. Stumble detection: CoM y-axis acceleration > 2.0g while `S_t` is `FOOTWORK` or `TOPROCK` → -8.0 instant.

#### Scenario: Wobble during footwork
- **WHEN** `V_t < 2.0` for 7 consecutive frames while `S_t = FOOTWORK` and `B_t = 0`
- **THEN** EXEC SHALL decrease by 3.0 * 7 = 21.0

#### Scenario: Off-beat crash during powermove
- **WHEN** `V_t = 45.0` (3x the trailing 10-frame mean of 15.0) while `B_t = 0`
- **THEN** EXEC SHALL decrease by 15.0 instantly

### Requirement: Soul (SYNC) accumulator with exponential decay
The SYNC accumulator SHALL apply `SYNC_t = SYNC_{t-1} * (1 - sync_decay_rate)` every frame. On Phase Hit events: Perfect Freeze → +10.0, Vocal Chop → +8.0, Go-Down Sync Hit → +15.0. On Beat-Miss events: `B_t = 1` with no intersecting event → -2.0.

#### Scenario: Soul bar decay between beats
- **WHEN** SYNC = 80.0 and no beat hits for 2 seconds (60 frames at 30fps)
- **THEN** SYNC SHALL decay to `80.0 * (0.6)^60 ≈ 0.004` (effectively 0 within ~15 frames)

#### Scenario: Perfect Freeze bonus
- **WHEN** Freeze detected on a downbeat within the state-specific tolerance window
- **THEN** SYNC SHALL increase by `phase_hit_bonus` (10.0)

### Requirement: Mind (VARIETY) accumulator with no decay
The VARIETY accumulator SHALL be `(unique_states_visited / total_frames) * 100.0`. No decay is applied. A warning SHALL fire when the ratio drops below `vocabulary_high_threshold / 100.0`.

#### Scenario: Dancer visits all three states
- **WHEN** a 764-frame sequence contains frames in TOPROCK (55), POWERMOVE (382), and FOOTWORK (307) with one 16-frame TRANSITION gap
- **THEN** VARIETY SHALL be `(3 / 764) * 100.0 ≈ 0.39` (low — typical for a single sequence; meaningful across multiple rounds)

### Requirement: State-specific beat tolerance windows
The beat-matching tolerance window SHALL vary by dance state: TOPROCK = 45ms, FOOTWORK = 60ms, POWERMOVE = 90ms, FREEZE (event) = 45ms, TRANSITION = 45ms. This accounts for biomechanical realities: rotational physics makes sub-50ms sync mechanically impossible during powermoves.

#### Scenario: Powermove beat drift tolerated at 50ms
- **WHEN** a velocity spike occurs 50ms after a beat onset while `S_t = POWERMOVE`
- **THEN** the system SHALL count it as a Phase Hit (within 90ms window)

#### Scenario: Toprock beat drift rejected at 50ms
- **WHEN** a velocity spike occurs 50ms after a beat onset while `S_t = TOPROCK`
- **THEN** the system SHALL NOT count it as a Phase Hit (outside 45ms window)

### Requirement: Beat confidence gate
The `audio_beats.json` `beats_confidence` value SHALL act as a binary filter. If `beats_confidence < 1.5`, the entire Soul accumulator SHALL be disabled for that sequence (SYNC locked to baseline). If `>= 1.5`, all beats SHALL be treated as equal-weight ground truth.

#### Scenario: Low-confidence beats rejected
- **WHEN** a sequence has `beats_confidence = 1.32`
- **THEN** the SYNC bar SHALL render grey at baseline; no beat-kill events SHALL fire

#### Scenario: High-confidence beats accepted
- **WHEN** a sequence has `beats_confidence = 3.34`
- **THEN** all 50 beat timestamps SHALL be used at equal weight for Phase Hit detection
