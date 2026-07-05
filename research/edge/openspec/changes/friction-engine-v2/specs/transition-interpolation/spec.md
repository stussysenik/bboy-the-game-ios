## ADDED Requirements

### Requirement: Cubic spline on bounding box during gaps
During TRANSITION gaps where no keypoint data exists, the system SHALL apply cubic spline interpolation to the bounding box array `[x, y, w, h]` using the last frame of the outgoing segment and the first frame of the incoming segment as control points. This provides visual continuity for the HUD bounding box and Balance Axis rendering.

#### Scenario: 16-frame gap interpolation
- **WHEN** the outgoing segment ends at frame 5935 with box `[900, 200, 400, 700]` and the incoming segment starts at frame 5951 with box `[850, 400, 350, 300]`
- **THEN** frames 5936 through 5950 SHALL receive smoothly interpolated `[x, y, w, h]` values that morph continuously between the two endpoints

### Requirement: Skeleton alpha-fade during gaps
During TRANSITION gaps, the COCO skeleton rendering SHALL alpha-fade to 0% opacity over the first 3 frames and remain invisible for the remainder of the gap. No synthetic joint positions SHALL be generated.

#### Scenario: Skeleton fade on gap start
- **WHEN** a TRANSITION gap begins at frame 5936
- **THEN** frames 5936-5938 SHALL render the skeleton at 67%, 33%, 0% opacity respectively; frames 5939-5950 SHALL have no skeleton visible

### Requirement: Scoring suspension during interpolation
The Friction Engine SHALL suspend all scoring calculations during TRANSITION frames where data is interpolated. Upon receiving the first 3 frames of real ground-truth data from the incoming segment, the engine SHALL back-calculate the physical impact impulse (`ΔV / Δt`) retroactively and evaluate Beat-Kill detection against the last known downbeat timestamp.

#### Scenario: Back-calculated Go-Down impact
- **WHEN** the incoming segment provides frames 5951, 5952, 5953 with real keypoint data
- **THEN** the engine SHALL compute `impact = |V_5953 - V_splined_end| / (3/30.0)` and if a beat onset exists within 45ms of the gap midpoint, award a Go-Down Sync Hit (+15.0 to SYNC)

### Requirement: Scoring weight at 0.5x for interpolated events
Any Friction Engine event whose trigger timestamp falls within an interpolated frame SHALL be flagged with `confidence: synthetic` and weighted at 0.5x in the accumulator.

#### Scenario: Beat-kill detected during interpolated frame
- **WHEN** a Perfect Freeze is detected at frame 5940 (interpolated TRANSITION)
- **THEN** the SYNC bonus SHALL be `phase_hit_bonus * 0.5` (5.0 instead of 10.0) and the event SHALL carry `confidence: synthetic`
