# breaking-lab

Marimo notebook + dashboard over the **BRACE** breakdancing keypoint dataset.
Prototype on the M1, train on **molab**'s Blackwell GPU. Git is the source of truth.

## Workflow

```bash
make boot     # once — install env
make dev      # daily — edit notebook.py live (Claude Code)
make fetch    # get BRACE keypoints → data/keypoints/*.parquet
make dash     # serve as a dashboard
make ml       # add torch — only when training
git push      # sync everywhere
```

**GPU:** open the GitHub-synced notebook on [molab](https://molab.marimo.io),
toggle the Blackwell GPU (header), run `python notebook.py`. Export checkpoints
with `mo.download(...)`. Nothing lives on molab — push to git.

## Layout

| path | what |
|---|---|
| `notebook.py` | notebook + dashboard |
| `src/breaking_lab/` | logic (load + normalize) |
| `scripts/fetch_brace.py` | download + compact keypoints |
| `theme.css` | design tokens |
| `data/keypoints/` | committed parquet |
| `docs/legacy-research/` | migrated prior research |

BRACE — ECCV 2022, [dmoltisanti/brace](https://github.com/dmoltisanti/brace).
License **S-Lab 1.0 (non-commercial)**.
