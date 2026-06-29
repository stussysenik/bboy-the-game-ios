import marimo

__generated_with = "0.20.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import sys
    from pathlib import Path

    import marimo as mo
    import numpy as np
    import pandas as pd

    REPO = Path.cwd()
    _src = REPO / "src"
    if _src.exists() and str(_src) not in sys.path:
        sys.path.insert(0, str(_src))

    from breaking_lab import load_keypoints, normalize_pose  # noqa: E402

    return REPO, load_keypoints, mo, normalize_pose, np, pd


@app.cell
def _(REPO, mo):
    # Design system: inject tokens + component classes.
    _css = (REPO / "theme.css").read_text() if (REPO / "theme.css").exists() else ""
    mo.Html(f"<style>{_css}</style>")
    return


@app.cell
def _(REPO, load_keypoints):
    df = load_keypoints(REPO / "data" / "keypoints")
    return (df,)


@app.cell
def _(df, mo):
    _has = len(df) > 0
    _frames = f"{len(df):,}" if _has else "—"
    _vids = f"{df['video_id'].nunique():,}" if _has else "—"
    _years = f"{df['year'].nunique()}" if _has else "—"
    _state = "live" if _has else "run `make fetch`"
    mo.Html(
        f"""
        <div class="bl-hero">
          <span class="bl-pill">BRACE · keypoints · {_state}</span>
          <h1>breaking<span class="bl-mark">·</span>lab</h1>
          <p>Motion research over the BRACE breakdancing dataset —
             prototype on the M1, burst to molab's Blackwell when it's time to train.</p>
          <div class="bl-stat-row">
            <div class="bl-stat"><div class="bl-num">{_frames}</div><div class="bl-lbl">frames</div></div>
            <div class="bl-stat"><div class="bl-num">{_vids}</div><div class="bl-lbl">videos</div></div>
            <div class="bl-stat"><div class="bl-num">{_years}</div><div class="bl-lbl">years</div></div>
          </div>
        </div>
        """
    )
    return


@app.cell
def _(df, mo):
    mo.md("### Data access") if len(df) else mo.md(
        "### Data access\n"
        "> No keypoints yet. Run **`make fetch`** to download + compact BRACE into "
        "`data/keypoints/*.parquet` (small enough to commit straight into git)."
    )
    return


@app.cell
def _(df, mo):
    mo.ui.table(df.head(500), pagination=True) if len(df) else None
    return


@app.cell
def _(mo):
    # Training is gated behind a button + mo.stop so marimo's reactivity never
    # re-fires a long run when an unrelated cell changes. This is THE idiom.
    run = mo.ui.run_button(label="▶ train (needs `uv sync --extra ml`)")
    run
    return (run,)


@app.cell
def _(df, mo, normalize_pose, np, run):
    mo.stop(not run.value, mo.md("_Press the button to start a training step._"))
    mo.stop(len(df) == 0, mo.md("_No data — run `make fetch` first._"))

    # Heavy deps imported lazily so the daily dashboard boot never pays for torch.
    import torch  # noqa: F401

    # Example: normalize a batch of poses (aspect-ratio invariant) before any model.
    _xy = np.stack(df["keypoints"].head(256).to_list()).reshape(-1, 17, 2)
    _norm = normalize_pose(_xy)
    mo.md(f"Normalized **{_norm.shape[0]:,}** poses → canonical skeleton space "
          f"`{_norm.shape}`. Wire your synthesis model in here.")
    return


@app.cell
def _(mo):
    mo.md(
        """
        ---
        **molab / Blackwell** — push to GitHub, open the synced molab notebook,
        toggle the GPU (specs button in the header), then run training as a script:
        `python notebook.py`. Export checkpoints via `mo.download(...)` or push to
        HF/R2. Nothing important lives on molab — git is the source of truth.
        """
    )
    return


if __name__ == "__main__":
    app.run()
