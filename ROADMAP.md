# breaking-lab — roadmap

Goal: prototype **HUDs** over BRACE breakdancing motion, establish a
**geometric-algebra math baseline**, and run **many fast experiments** with tight
feedback loops. Git is the source of truth; prototype on the M1, burst to molab's
Blackwell GPU only when a run actually needs it.

## The pipeline (and where data lives)

```
BRACE zip ──fetch_brace.py──▶ data/keypoints/*.parquet   (canonical · git)
                                       │
                          store.keypoint_db ──▶ DuckDB read-lens (fast SQL slicing)
                                       │
                       keypoints.normalize_pose ──▶ canonical skeleton space
                                       │
                            ga.py [Phase 3] ──▶ geometric-algebra features
                                       │
                          notebook.py HUD cells ──▶ live visualization (GUI)
                                       │
                       experiments.log_run ──▶ data/experiments/runs.jsonl  (loop · git)
```

**Storage spine.** Two things must reproduce across M1↔molab, so they live in git:
the keypoint **parquet** and the **experiment log**. DuckDB is a read-only lens over
the parquet (no server, no memory blowup). Heavy artifacts (raw videos, model
checkpoints) stay gitignored; the first real checkpoint pushes to **HF Hub**
(Phase 4) — no remote bucket is provisioned speculatively.

## Working mode

You live in the **marimo GUI**; the agent pairs into the *same live kernel*.
`make pair` launches the notebook with the MCP server on (`--mcp --no-token`), and
the agent connects via the marimo MCP + the `marimo-pair` skill. **While a session
is live, the kernel is the source of truth — the `.py` file is written by the
kernel, not edited directly.** Push to git to sync; open the GitHub-synced notebook
on molab and toggle the Blackwell GPU when a phase needs it.

## Phases — each one small, verifiable, closes a loop

- **Phase 0 — Foundation** ✅ *(this commit)*
  Storage spine + pairing wired. `store.keypoint_db`, `experiments.log_run`,
  `data/{keypoints,features,experiments}/` contract, marimo MCP + `make pair`.
  *Done when:* `import breaking_lab` works and `keypoint_db` returns a green
  (empty) `keypoints` view before any fetch.

- **Phase 1 — Data live** ✅
  `make fetch` → real BRACE parquet (334,020 frames · 81 videos · 6 years ·
  toprock/footwork/powermove). Hero stats + a reactive **year × move** filter in the
  notebook, all driven by DuckDB counts off `keypoint_db`.
  *Done when:* the dashboard shows real frame/video/year numbers from SQL. ✅
  *Schema:* `year, video_id, segment, move, frame, keypoints, box`. Keypoints are
  stored **flat (51 = 17×3 `[x,y,score]`)** — `reshape(-1, 17, 3)` to recover,
  `[..., :2]` to drop the (always-1.0) detector score.

- **Phase 2 — HUD baseline**
  Render the COCO-17 skeleton over a selected frame/segment (altair/SVG) from
  normalized poses; scrub frames; draw the limb edges.
  *Done when:* you can pick a segment and watch the skeleton move.

- **Phase 3 — Geometric-algebra baseline**
  `ga.py`: poses/limbs as multivectors (PGA/CGA), rotors for joint rotation,
  invariant features (joint angles, bivector areas). Log baselines via `log_run`.
  *Done when:* a baseline metric is logged and reproducible from the parquet.

- **Phase 4 — Experiments at scale / molab burst**
  Parameter sweeps over DuckDB-sliced data; compare runs from `runs.jsonl`. When a
  model/checkpoint appears, add the one HF Hub push helper; run heavy jobs on molab
  Blackwell via pairing.
  *Done when:* many runs are comparable and GPU work is one push + toggle away.
