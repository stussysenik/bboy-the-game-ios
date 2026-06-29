# breaking-lab

Motion research over the **BRACE** breakdancing keypoint dataset. One marimo
project that is both a **notebook** (prototype) and a **dashboard** (data access),
local on the M1, GPU-burst on **molab** (NVIDIA RTX Pro 6000 Blackwell, 96 GB).

This is the consolidated research home — the canonical place the bboy/breaking
*research* lineage lives. Earlier thinking is preserved in
[`docs/legacy-research/`](docs/legacy-research/) (physics model, kinetic chain,
prior analysis scripts). The breakdex *app* builds are intentionally separate.

## Boot it (every day)

```bash
make boot     # once: install the lightweight env (uv)
make dev      # ☀️ daily: marimo edit --watch  (Claude Code edits notebook.py)
make dash     # serve it as a read-only data dashboard
make fetch    # download + compact BRACE keypoints -> data/keypoints/*.parquet
```

`make help` lists everything. The daily env is deliberately light (marimo + data
libs) so boot is fast; heavy ML is opt-in:

```bash
make ml       # add torch — when training locally or before going to molab
```

## How sync works

```
       GitHub repo = SINGLE SOURCE OF TRUTH
       notebook.py · data/keypoints/*.parquet · src/ · theme.css
            ▲ push                              pull (auto) │
   M1 Max (home base)                            molab (GPU burst)
   marimo edit --watch + Claude Code             GitHub-synced notebook
   git commit && git push                        toggle Blackwell · python notebook.py
```

- **Code + keypoints live in git.** BRACE keypoints compact to parquet and fit
  under GitHub's 100 MB/file limit, so the data travels *with* the repo — no bucket.
- **molab is a runtime, never the truth.** Its 12 h / 90 min-idle kills are
  harmless because nothing important lives there. Set up a GitHub-synced notebook
  on the molab homepage pointing at this repo's `notebook.py`.
- **Exporting from Blackwell:** small checkpoints → commit; big → `mo.download()`
  or push to a HuggingFace dataset / Cloudflare R2 bucket (any S3-compatible store).

## Layout

| path | what |
|---|---|
| `notebook.py` | the notebook **and** the dashboard (marimo) |
| `src/breaking_lab/` | logic: keypoint load + normalization (UI stays dumb) |
| `scripts/fetch_brace.py` | download + compact BRACE keypoints to parquet |
| `theme.css` | design-system tokens + components |
| `data/keypoints/` | committed parquet shards (the dataset) |
| `docs/legacy-research/` | migrated prior research (physics, kinetic chain, scripts) |

## Dataset & license

BRACE — *The Breakdancing Competition Dataset for Dance Motion Synthesis* (ECCV 2022).
334,538 keypoint frames, 81 videos, 64 dancers, 3h32m, Red Bull BC One footage.
<https://github.com/dmoltisanti/brace> · **License: S-Lab 1.0 — non-commercial.**
Fine for research and an open portfolio; do not build a commercial product on it.
