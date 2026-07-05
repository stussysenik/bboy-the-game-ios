# The Big Plan — Prototype to Pitch

Goal: a working measurement + overlay prototype strong enough to pitch
Red Bull BC One and WDSF. Everything ordered so each phase produces a usable
artifact even if the project stops there.

## The load-bearing technical risk (name it first)

**Every off-the-shelf pose estimator is trained on upright humans.** Breaking
is adversarial input: inverted bodies (headspins, freezes), extreme motion blur
(airflares at high angular velocity), self-occlusion, floor contact. The moves
that matter most are exactly where generic models fail. The whole project's
feasibility hinges on Phase 1 proving we can track *inverted, fast* bodies.
Mitigations baked into the plan: 120/240fps slo-mo capture (iPhone native),
temporal models over per-frame ones, and a breaking-specific fine-tune dataset
(real footage + mocap-derived synthetic data from the reference lab).

## Model strategy ("use the right models")

| Tier | Model | Role |
|---|---|---|
| 0 — baseline | Apple Vision `VNDetectHumanBodyPose3DRequest` (17 joints, 3D, on-device) | Free, private, fast. First measurement pass; may already suffice for rev counting via torso orientation. |
| 1 — accuracy | RTMPose / ViTPose → Core ML conversion | Higher-fidelity 2D/3D keypoints when Tier 0 breaks on inversion. |
| 2 — research-grade | WHAM / HybrIK (SMPL body-model fitting, world-grounded) | Full-body dynamics: center of mass, angular momentum, gravity-consistent trajectories. Offline analysis mode, Mac-side. |
| 3 — bespoke | Fine-tuned pose model on breaking data | The moat. Trained on labeled battle footage + synthetic renders from mined mocap (private lab). |

Physics layer sits on top of whichever tier: COM estimation from segment mass
distribution, angular velocity from torso/pelvis orientation quaternions,
rev counting as unwrapped rotation angle / 2π, airtime from ballistic COM fit.

Stack: **Swift/SwiftUI + Vision + Core ML + AVFoundation, Metal for overlay
rendering.** Mac Catalyst / native macOS for the analyst app; iPhone/iPad for
capture and live overlay. No Nim. Ghidra (private lab only) scripted in Python.

## Phases

### Phase 0 — Taxonomy & Rubric v0 (paper, ~1 week)
- Enumerate ~30 canonical moves (toprock / footwork / power / freezes) with,
  per move: the measurable quantities that define it and its execution criteria.
- Draft Code of Points v0: difficulty values + deduction table. Mark every
  authored weight explicitly (Layer 2 honesty).
- **Deliverable:** `docs/rubric/` — the open standard, v0. This document alone
  is pitchable to WDSF as a governance artifact.

### Phase 1 — Measurement MVP (the feasibility gate, ~4 weeks)
- macOS/iPad app: import video → 3D pose track → metrics for **three signature
  moves only**: windmill (rev count), airflare (rev count + airtime), freeze
  (hold duration + stillness score).
- Validate against hand-labeled 240fps footage. Target: rev count exact-match
  ≥95% on clean footage; publish the error bars honestly.
- **Deliverable:** side-by-side video — human judge guess vs. measured truth.
  This is the "wow" asset. **Go/no-go gate:** if inverted-pose tracking can't
  hit target even with Tier 1 models, pivot Phase 3's fine-tune forward.

### Phase 2 — Broadcast overlay (the pitch demo, ~4 weeks)
- Real-time (or near-real-time replay) visual overlay on battle footage:
  rev counter ticking live, airtime readout, stillness meter during freezes,
  BPM phase-lock indicator during footwork. Broadcast-grade motion design.
- **Deliverable:** 90-second demo video + TestFlight build. This IS the
  Red Bull BC One pitch: a TV replay product, like Hawk-Eye for breaking.

### Phase 3 — Rubric engine + reproducibility guarantee (~4 weeks)
- Move classifier (which move was that?) feeding Code of Points v0 scoring.
- Battle mode: two athletes, per-round difficulty + execution scores.
- The guarantee, demonstrated: same video in twice → bit-identical score out.
  Versioned rubric; score artifacts cite rubric version + model version.
- **Deliverable:** scored full battle from real footage, with audit trail.

### Phase 4 — Reference lab (private, parallel background thread)
- PPSSPP (B-Boy shipped on PSP — far easier than PS2 RE) as gameplay oracle.
- Ghidra + asset-format RE to mine the licensed mocap move library →
  taxonomy cross-check + synthetic training renders for the Tier 3 fine-tune.
- **Never distributed.** Feeds Phases 0 and 1's model work only.

### Phase 5 — "Bboy 2," the game (public surface, post-pitch)
- The same engine pointed at the player: camera-based training ladders
  ("hold that chair freeze 3s", "windmill ×3"), scored battles, ghost replays.
- 100% original assets. This is the consumer surface once the engine is proven.

## Pitch package (assembled after Phase 2)

1. 90-second overlay demo video (Phase 2)
2. TestFlight build reviewers can run on their own footage
3. One-pager: the gymnastics-precedent narrative (VISION.md distilled)
4. Code of Points v0 document (Phase 0) — the WDSF governance hook
5. Honest accuracy report from Phase 1 (error bars build trust; hype kills it)

## Sequencing logic

Phase 1 is the only genuinely risky phase — everything after it is engineering
and design. So the plan front-loads the feasibility gate and keeps the paper
work (Phase 0) first so even a failed gate leaves a pitchable standard doc.
