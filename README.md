# Breaking Judge Engine — "Bboy: The Game" project

**One engine, three surfaces.** The core product is an objective, physics-grounded
measurement + scoring engine for competitive breaking (computer vision +
biomechanics, treated as a signal-to-noise problem), running natively on Apple
devices. The game, the emulation lab, and the reverse-engineering work are all
surfaces or feeders of that engine.

## Documents

| Doc | What it holds |
|---|---|
| [docs/VISION.md](docs/VISION.md) | The thesis, the two-layer objectivity model, the gymnastics precedent, legal boundaries |
| [docs/PLAN.md](docs/PLAN.md) | The big plan — phases, deliverables, tech stack, model choices, pitch package |
| [docs/OPEN-QUESTIONS.md](docs/OPEN-QUESTIONS.md) | Unresolved design-tree branches from the grill session |

## The one-line pitch

> Gymnastics got a Code of Points 50 years ago. Breaking judges are still scoring
> rotational athletics by eye, in real time, with no replay and no numbers.
> We measure what actually happened — revolutions, airtime, stillness, tempo —
> and score it against an open, versioned rubric. Same run, same score, every time.

## Decisions locked so far (2026-07-05 grill session)

1. **The engine is the product.** "Bboy 2" the game is a surface on top of it.
2. **Public/private split.** The judging engine + the new game are the public
   artifacts. Emulation of the 2006 B-Boy title and Ghidra reverse-engineering of
   it are a **private R&D lab only** — never distributed (Sony/FreeStyleGames
   copyright). Public binaries contain zero original code or assets.
3. **Two-layer objectivity.** Layer 1: Measurement (pure CV/biomechanics —
   genuinely objective, reproducible). Layer 2: Rubric (an open, versioned
   Code of Points mapping measurements → score — transparent and consistent,
   honestly acknowledged as authored, like gymnastics' CoP).
4. **Musicality/artistry is out of the guarantee.** It stays human-judged or is
   shipped as an explicitly opinionated, clearly-labeled module. The technical
   guarantee covers the countable physical axis only.
5. **Target: prototype + pitch for Red Bull BC One and WDSF.**
6. **Stack: Swift-native on Apple.** Nim is dropped (no load-bearing role);
   Ghidra stays, scoped to the private research lab.

## Prior art

Your git history reflects months of work across ~15 repos. Consolidated here — see [docs/PRIOR-ART.md](docs/PRIOR-ART.md). Highlights now living in `research/`:

- **`research/edge/`** — EDGE, your deterministic biomechanical scoring engine (the closest thing to the real product; port this to Swift).
- **`research/breaking-lab/`** — BRACE dataset pipeline (Phase 1 ground truth).
- **`research/extreme-motion-snapshot/`** — model ladder (CoTracker3/MotionBERT/SAM3D/GVHMR) + musicality POC.

`breakdex-flutter` (21 GB, the training-app surface) stays a separate referenced repo.
