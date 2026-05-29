# Proposal: Friction Engine V2

## Summary

Upgrade the EDGE monolith pipeline from motion-contour heuristics to a BRACE-dataset-verified biometric telemetry engine. All architectural contracts were stress-tested against ground truth data from the BRACE dataset (Section 3.1: continuous sequences, Section 3.3: Essentia audio features, Section 4.2: pose ambiguity). Golden asset: `N5Qu7t4Mb4I.5` (Hong 10, Red Bull BC One 2013 World Final).

## Motivation

The current `src/engine/scoring.py` uses motion-contour area as a velocity proxy (coverage * 500) and treats all beat hits with a flat 2.0 velocity threshold. This produces false positives during powermoves (rotational inertia increases contour area irrespective of rhythmic intent) and false negatives during freeze arrests (zero contour motion = zero velocity). The ingested `audio_beats.json` is unused — only librosa onset envelopes are consulted.

## What Changes

- **Spine-length normalization** replaces bounding-box and contour-based spatial denominators (fixes phantom velocity artifact during Go-Downs)
- **Vocabulary state machine** (`TOPROCK/POWERMOVE/FOOTWORK/TRANSITION/FREEZE`) replaces opaque velocity thresholds
- **TRANSITION gap detection** with cubic spline interpolation on `[x,y,w,h]` for visual continuity; Friction Engine scoring suspended during gaps
- **State-specific beat tolerance windows** (45/60/90/45ms) replace the flat 2.0-velocity freeze detector
- **Visual event dispatch table** with Z-stack priority suppression replaces the single-shockwave logic
- **Wall-clock master loop** with `time.monotonic()` and audio DAC drift correction replaces `frame_id / fps`
- **Pre-flight librosa fallback** for sequences absent from `audio_beats.json`

## Capabilities

- spatial-normalization
- vocabulary-state-machine
- transition-interpolation
- friction-engine
- visual-dispatch
- wall-clock-master
- audio-fallback
