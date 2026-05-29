## ADDED Requirements

### Requirement: Visual event dispatch table
The system SHALL maintain a dispatch table mapping detection events to HUD element triggers. Each event has a Priority (1=Absolute, 2=High, 3=Standard), a set of triggered elements, scale/transformation rules, opacity curves, and frame duration.

#### Scenario: Perfect Freeze event dispatch
- **WHEN** a Priority 1 Perfect Freeze is detected
- **THEN** the system SHALL trigger Crimson Shockwave (0→1.5x width, 100%→0% opacity, 15 frames), Soul Bar (1.1x pop), and Bounding Box (locks to 80% solid Neon Crimson, held until velocity resumes)

#### Scenario: Crash event dispatch
- **WHEN** a Priority 1 Crash is detected
- **THEN** the system SHALL trigger Amber Tech Flash (80%→0% burst, 20 frames), Tech Bar (negative step drop), and Bounding Box (X/Y axis jitter ±5px, 90% Amber)

#### Scenario: Go-Down Sync Hit dispatch
- **WHEN** a Priority 2 Go-Down Sync Hit is detected
- **THEN** the system SHALL trigger Crimson Shockwave (0→1.0x width, 80%→0%, 10 frames), Soul Bar (standard increment), and Motion Trails (widen to 8px, 60% opacity)

### Requirement: Z-stack rendering order
The render pipeline SHALL composite elements in fixed Z-order: Z-0 (Floor): Crimson Shockwaves, Z-1 (Actor): Motion Trails and State-Shift Bounding Box, Z-2 (Overlay): Electric Green Balance Axis, Z-3 (Screen Edge): ImGui/Skia Telemetry Bars and Amber Tech Flash.

#### Scenario: Shockwave renders behind bounding box
- **WHEN** a Crimson Shockwave and a Bounding Box are both active
- **THEN** the Shockwave SHALL render at Z-0, appearing behind the Bounding Box at Z-1

#### Scenario: Balance Axis renders on top of bounding box
- **WHEN** a Balance Axis and a State-Shift Bounding Box are both active
- **THEN** the Balance Axis SHALL render at Z-2, appearing in front of the Bounding Box at Z-1

### Requirement: Priority-based visual suppression
When two events contend for the same screen space, the higher-priority event SHALL suppress the lower-priority event's visuals. Priority 1 events SHALL force opacity to 0% on conflicting Priority 2 and 3 elements for their full duration.

#### Scenario: Crash suppresses Wobble visuals
- **WHEN** a Priority 1 Crash and Priority 3 Wobble fire simultaneously
- **THEN** the Wobble's Amber Axis shift SHALL be suppressed; the Balance Axis SHALL shatter entirely (opacity 0%) for the Crash duration (20 frames)

#### Scenario: Perfect Freeze culls motion trails
- **WHEN** a Priority 1 Perfect Freeze triggers
- **THEN** all Z-1 Motion-Blur Trails SHALL be instantly culled (opacity forced to 0%) for the freeze duration

### Requirement: State-driven bounding box visual language
The bounding box SHALL visually adapt to the current `S_t`: TOPROCK renders relaxed tracking of shoulders/hips, FOOTWORK focuses on floor-plane ankle tracking, POWERMOVE dynamically widens with motion-blur trails on limbs, TRANSITION SHALL drop color-coded box and show only Green Balance Axis.

#### Scenario: Toprock to PowerMove visual shift
- **WHEN** `S_t` transitions from TOPROCK to POWERMOVE
- **THEN** the bounding box SHALL widen and motion-blur trails SHALL activate behind limb joints

#### Scenario: TRANSITION drops bounding box color
- **WHEN** `S_t = TRANSITION`
- **THEN** the bounding box color fill SHALL become transparent; only the Electric Green Balance Axis SHALL remain fully visible
