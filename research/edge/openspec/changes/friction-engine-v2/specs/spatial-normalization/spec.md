## ADDED Requirements

### Requirement: Spine-length normalization denominator
The system SHALL compute the Center of Mass (CoM) velocity using spine-length normalization rather than bounding-box or contour-area denominators. The spine length `S_frame` is the Euclidean distance between the neck midpoint (COCO indices 5,6: shoulders) and the pelvis midpoint (COCO indices 11,12: hips). All spatial displacements SHALL be divided by `S_frame` to produce scale-invariant normalized coordinates.

#### Scenario: Toprock bounce with stable spine length
- **WHEN** the dancer performs a standing toprock bounce and the bounding box height oscillates between 700 and 750 pixels while spine length remains ~300 pixels
- **THEN** the normalized CoM velocity SHALL remain proportional to true physical displacement, not the box height variation

#### Scenario: Go-Down transition with collapsing bounding box
- **WHEN** the dancer drops from toprock to footwork and the bounding box height collapses from 737 to 250 pixels over a 16-frame gap
- **THEN** the spine-anchored CoM velocity SHALL reflect actual vertical displacement, not a denominator-contraction artifact

### Requirement: COCO-17 keypoint access
The system SHALL isolate shoulder indices (5,6) and hip indices (11,12) from the 17-joint COCO array after stripping the trailing confidence value. The neck midpoint SHALL be `(k[5] + k[6]) / 2` and the pelvis midpoint SHALL be `(k[11] + k[12]) / 2`. If any required joints are missing or have zero confidence, the system SHALL fall back to bounding-box-based normalization for that frame.

#### Scenario: All four spine joints present
- **WHEN** COCO indices 5, 6, 11, and 12 all have confidence > 0
- **THEN** the system computes `S_frame = ||neck - pelvis||_2` and uses it as the spatial denominator

#### Scenario: Occluded hips during powermove
- **WHEN** hip joints (indices 11,12) are occluded and have zero or missing data
- **THEN** the system SHALL fall back to bounding-box height as denominator and flag the frame with `confidence: degraded`
