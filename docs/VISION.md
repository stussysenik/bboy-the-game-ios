# Vision — An Objective Judging Engine for Breaking

## The problem (signal-to-noise framing)

Competitive breaking is judged by the WDSF **Trivium** system: Physical
(technique/variety), Interpretive (performativity/musicality), Artistic
(creativity/personality). In practice, the *technical* axis — the part that is
literally countable — is scored by eye, live, with no replay, no instrumentation,
and no reproducibility. Two judges watching the same airflare disagree on
revolution count. That is measurement noise on top of a clean physical signal.

The athlete's body is a gravity-bound rigid-body system. Revolutions, airtime,
center-of-mass trajectory, freeze stillness, limb symmetry, footwork tempo vs.
music BPM — these are physical quantities. The signal exists; today's judging
throws it away. **We extract the signal.**

## The two-layer objectivity model (the is/ought split)

The core intellectual honesty of this project, settled in the design grill:
physics measures *what happened*; a score is a *chosen valuation*. Pretending
the rubric falls out of Newton is how "objective AI judge" projects die. So:

### Layer 1 — Measurement (the guarantee)
Pure CV + biomechanics. Input: video. Output: physical quantities with
uncertainty bounds. **Guarantee: objective, reproducible — same input, same
numbers, every time.** No opinions live in this layer.

Examples of measured quantities:
- Revolution count + angular velocity profile (windmill, flare, airflare, headspin)
- Airtime and center-of-mass apex height
- Freeze hold duration + stillness (joint-velocity RMS below threshold)
- Footwork step rate and phase-lock against detected music BPM
- Set-to-set repetition / variety (move-sequence similarity)
- Form quantities: leg extension angles, pike/straddle classification, symmetry

### Layer 2 — Rubric (the open standard)
A versioned, published **Code of Points for breaking**: each move has a
difficulty value; execution deductions are defined against measurable form
criteria. **Guarantee: transparency and consistency** — the weights are
authored, but they are public, versioned, and applied identically to everyone.
Community-auditable, like gymnastics' CoP revisions each Olympic cycle.

### Out of scope for the guarantee
Musicality, creativity, personality — acknowledged opinionated. Either left to
human judges (engine hands them clean technical numbers) or shipped later as an
explicitly labeled opinionated module. Never marketed as objective.

## The precedent (how to pitch it)

The pitch anchor is **not** "AI beats Trivium." It is: **gymnastics, diving,
and figure skating already solved this** — Difficulty score (published table)
+ Execution score (defined deductions). Breaking is the only major scored
acrobatic sport without a Code of Points and without instrumentation. We bring
both, and CV is merely the instrument. 50 years of precedent, new sensor.

Pitch targets: **Red Bull BC One** (innovation/broadcast angle: live overlay is
a TV product) and **WDSF** (governance angle: reproducible technical scoring).

## One engine, three surfaces

1. **Judging/overlay app (public, the pitch).** Import or point camera at a
   battle; get live measurement overlay (rev counter, airtime, stillness meter)
   and rubric scores. Broadcast-grade visuals.
2. **The game — "Bboy 2" (public, later).** You break in front of the camera;
   the same engine measures and scores you. Training ladders, battles,
   ghost-replays. A spiritual successor to B-Boy (2006), 100% original code
   and assets.
3. **Reference lab (private, never distributed).** PPSSPP/PCSX2 emulation of
   the original B-Boy title as a gameplay/feel oracle, plus Ghidra mining of
   its motion-captured move library as taxonomy reference and synthetic
   training data for the pose models. Research use on personally-owned copies;
   nothing from it ships.

## Legal boundaries (hard lines)

- **Never distribute** original B-Boy (2006) code, assets, ROMs, or emulator
  bundles containing them. Sony/FreeStyleGames copyright.
- RE for study/interoperability on your own copy: defensible. Publishing
  derived binaries: not.
- Everything public is clean-room: our code, our animations, our art, our
  move names (the move *taxonomy* itself — windmill, flare — is uncopyrightable
  common culture).
- Athlete video: consent + on-device processing by default (also a selling
  point: no footage leaves the device).
