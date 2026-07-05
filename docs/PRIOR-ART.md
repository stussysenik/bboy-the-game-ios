# Prior Art — what already exists, and what we centralize

Your git history absolutely reflects this project. You've circled this idea for
months across ~15 repos. The problem was never lack of work — it's that the work
is **scattered**, so each restart re-litigates decisions instead of compounding.
This repo (`bboy-the-game-ios`) is now the **hub**. Below is what got pulled in,
what got referenced, and what stays where it is.

## The three lineages in your history

Your attempts cluster into three streams that map cleanly onto the three engine
surfaces in [PLAN.md](PLAN.md):

### 1. The measurement/scoring engine (the core — most valuable prior art)
- **`breaking-flow` → EDGE** (`research/edge/`, imported with full history).
  This is the closest thing to the real product: deterministic biomechanical
  analysis, spine-normalized camera-agnostic kinematics, COM tracking, a
  three-accumulator "Friction Engine" (EXEC/SYNC/VARIETY mapping to
  body/soul/mind), librosa beat-grid musicality scoring, COCO skeleton HUD
  overlay. **This is Layer 1 + a first cut at Layer 2, already built.** Its
  "biomechanics over heuristics / uncheatable physics-based scoring" thesis is
  the exact thesis we sharpened in the grill. Start here.
- **`breaking-lab`** (`research/breaking-lab/`, imported with history). Marimo
  notebook + DuckDB pipeline over the **BRACE** dataset (ECCV 2022 breakdance
  keypoints). This is your **ground-truth data spine** for Phase 1 validation.
  Note: BRACE is **S-Lab 1.0 non-commercial** — fine for R&D, cannot ship in a
  commercial product. Clean-room data path needed before commercialization.
- **`autoresearch-playground/experiments/extreme-motion-reimpl`**
  (`research/extreme-motion-snapshot/`, snapshot only — history stays in
  autoresearch). Your model-selection ladder: CoTracker3, MotionBERT, SAM3D,
  GVHMR — explicitly optimized for "inverse poses, extreme articulation,
  occlusion-heavy motion." This is Phase 1's model-tier research **already
  scoped**, and its `POC.md` (musicality cross-correlation via GVHMR world-
  grounded SMPL) is a real proof-of-concept of the hardest measurement.

### 2. The move database / training app (a surface)
- **`breakdex-flutter`** (152 commits, 21 GB — NOT imported, stays in place).
  The most mature app: pocket video database for moves, FSRS spaced-repetition
  scheduling, Convex sync. This is the "capture/review/track" surface — a strong
  candidate to become the **Phase 5 game/training** front-end. 21 GB (video
  assets) is why it stays a **separate repo referenced by the hub**, not a
  subtree.
- Siblings: `breakdex`, `breakdex-mvp`, `breakdex-expo`, `clojure-breakdex-flutter`,
  `kotlin-mpl-compose-ui-breakdex`, `breaking-game-ui-database` — parallel
  platform experiments (Swift, Expo, CLJD, Kotlin MP, Gleam+Rails). These are
  **superseded**; mine them for ideas, don't carry them forward.

### 3. The reference lab (private)
- **`ghidra-gt-clojure`** — Ghidra + Glamorous Toolkit setup for RE work.
  Belongs to the private Phase 4 lab. Stays separate.

## The monorepo decision

**Yes — a monorepo, but a curated one, not a dumping ground.** The rule:

- **Import (subtree, keep history):** small, load-bearing research code that the
  engine builds on directly → `research/edge`, `research/breaking-lab`,
  `research/extreme-motion-snapshot`. Done.
- **Reference, don't import:** anything huge (video assets) or app-shaped that
  wants its own release cadence → `breakdex-flutter` (21 GB) stays its own repo;
  the hub links to it. Git subtrees choke on 21 GB of video; a monorepo is for
  *code that changes together*, not asset vaults.
- **The new native engine** (Swift/Vision/Core ML, Phase 1+) is authored fresh
  **inside this repo** under `engine/`, porting EDGE's proven math from Python.

So the layout the monorepo grows into:

```
bboy-the-game-ios/
├── docs/                     # vision, plan, rubric, prior-art (this hub's brain)
├── engine/                   # NEW — Swift-native measurement + rubric engine (Phase 1+)
├── research/
│   ├── edge/                 # EDGE Python engine — the proven prior art to port
│   ├── breaking-lab/         # BRACE data pipeline — Phase 1 ground truth
│   └── extreme-motion-snapshot/  # model ladder + GVHMR musicality POC
├── apps/                     # NEW — overlay app (Phase 2), game surface (Phase 5)
└── lab/                      # PRIVATE (gitignored/separate remote) — Ghidra, emulation
```

## What this changes about the plan

PLAN.md's Phase 1 said "build measurement MVP." Given EDGE exists, Phase 1 is
really **"port EDGE's deterministic biomechanics to Swift/Vision and validate the
inverted-pose tier against BRACE."** You are not starting from zero — you're
consolidating and re-platforming proven Python math onto native Apple, then
extending. That's a much stronger position than the plan assumed.
