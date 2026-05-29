# Design: Friction Engine V2

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                   wall-clock master (T7)                 │
│              time.monotonic() + DAC drift               │
└──┬──────────┬──────────┬──────────┬────────────────────┘
   │          │          │          │
   ▼          ▼          ▼          ▼
┌──────┐ ┌──────┐ ┌──────┐ ┌──────────┐
│Lens 1│ │Lens 2│ │Lens 3│ │Lens 4    │
│Spine │ │Audio │ │Vocab │ │Friction  │
│Norm  │ │Beats │ │State │ │Engine    │
│ (T2) │ │ (T9) │ │(T3)  │ │  (T5)    │
└──┬───┘ └──┬───┘ └──┬───┘ └────┬─────┘
   │         │         │          │
   V_t       B_t       S_t        F_t
   │         │         │          │
   └─────────┴─────────┴──────────┘
                  │
                  ▼
         ┌────────────────┐
         │ Visual Dispatch │
         │   Table (T6)   │
         │  Z-stack +     │
         │  Priority      │
         └───────┬────────┘
                 │
                 ▼
         ┌────────────────┐
         │  Skia/OpenCV   │
         │  HUD Render    │
         └────────────────┘
```

## Data Flow

1. **Pre-seek**: Video frame → sequence start. Audio sliced. `T_zero` recorded.
2. **Each frame**: `elapsed = monotonic() - T_zero`.
3. **Lens 1 (T2)**: Keypoints → spine length → normalized CoM → `V_t`.
4. **Lens 2 (T9)**: `elapsed` → beat lookup in cached array → `B_t ∈ {0,1}`.
5. **Lens 3 (T3)**: `frame_idx = int(elapsed * 30)` → state map lookup → `S_t`.
6. **Transition gaps (T4)**: If `S_t = TRANSITION` and no keypoints: spline on box, fade skeleton, suspend scoring.
7. **Lens 4 (T5)**: `(V_t, B_t, S_t)` → three accumulator updates → `F_t`.
8. **Dispatch (T6)**: Pending events → priority resolve → Z-stack render.
9. **Output**: Skia canvas → OpenCV `imshow`.

## Key Design Decisions

### Spine length over bounding box
Bounding box contracts during Go-Downs (737→250px height), creating phantom velocity spikes. Spine length (shoulders→hips) is a biological invariant that remains rigid regardless of body position.

### TRANSITION as explicit state
BRACE annotators left gaps between segments. These are physically significant (Go-Downs, Get-Ups). Emitting TRANSITION prevents mislabeling a vertical velocity spike as "broken toprock."

### Velocity-based freeze (not label-based)
BRACE has no `freeze` labels. Freezes are detected when `V_t < 2.0` for 5+ frames while `B_t = 1`. This is an EVENT, not a state — the underlying `S_t` remains unchanged.

### Cubic spline on box, not joints
Interpolating 17 joints over a 16-frame gap of violent contortion creates broken physics. Spline on the 4-element bounding box provides visual continuity without hallucinated biomechanics.

### Exponential decay on SYNC only
EXEC is penalty-only (subtraction). VARIETY is accumulation-only (no decay). SYNC uses `SYNC_t = SYNC_{t-1} * 0.6` per frame — a fighting-game combo-meter pattern that communicates musical momentum visually.

### Wall-clock over video clock
Video decode is non-deterministic. Wall-clock with frame-drop ensures audio and scoring never drift, even if rendering drops frames.
