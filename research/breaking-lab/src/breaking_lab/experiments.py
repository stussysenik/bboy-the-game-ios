"""Append-only experiment log — the iteration feedback loop.

Every iteration (a HUD tweak, a normalization change, a geometric-algebra baseline
run) appends one JSON line with its params + metrics to
`data/experiments/runs.jsonl`. Committed to git so runs are comparable across
machines and across the M1<->molab split. Plain JSONL, no tracker service — read
it back with pandas (`load_runs`) or DuckDB (`read_json_auto`).

    from breaking_lab import log_run
    log_run("data/experiments", kind="ga-baseline",
            params={"feat": "limb_rotors"}, metrics={"mpjpe": 41.2})
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import pandas as pd

_COLS = ["ts", "kind", "params", "metrics", "note"]


def log_run(
    log_dir: str | Path,
    *,
    kind: str,
    params: dict,
    metrics: dict,
    note: str = "",
) -> dict:
    """Append one run record and return it. Creates the log dir if needed."""
    log_dir = Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    rec = {"ts": time.time(), "kind": kind, "params": params, "metrics": metrics, "note": note}
    with (log_dir / "runs.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def load_runs(log_dir: str | Path) -> pd.DataFrame:
    """Load the run log as a DataFrame (empty, typed, if nothing logged yet)."""
    path = Path(log_dir) / "runs.jsonl"
    if not path.exists():
        return pd.DataFrame(columns=_COLS)
    return pd.read_json(path, lines=True)
