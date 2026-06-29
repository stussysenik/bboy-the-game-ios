"""Fetch BRACE keypoints and compact them into git-friendly parquet.

BRACE distributes COCO-17 keypoints as a zip of per-segment JSON. JSON is verbose;
we re-save as parquet (~5-10x smaller, binary) so the dataset fits under GitHub's
100 MB/file limit and rides inside the repo — no bucket needed.

Usage:
    python scripts/fetch_brace.py                 # download + compact
    python scripts/fetch_brace.py --zip path.zip  # use an already-downloaded zip

Keypoints only. Raw videos (several GB) are out of scope by default — they are
gitignored and fetched separately with yt-dlp if you ever need pixel overlays.

Dataset: https://github.com/dmoltisanti/brace  (license: S-Lab 1.0, non-commercial)
"""

from __future__ import annotations

import argparse
import io
import json
import sys
import zipfile
from pathlib import Path

import pandas as pd
import requests

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "data" / "keypoints"

# BRACE keypoints release asset. Verify/refresh from the repo's Releases page:
#   https://github.com/dmoltisanti/brace/releases
KEYPOINTS_URL = (
    "https://github.com/dmoltisanti/brace/releases/download/v1.0/dataset.zip"
)


def _flatten(keypoints: list | None) -> list[float] | None:
    """COCO-17 [[x,y,score], ...] -> flat [x,y,score, ...] (length 51)."""
    if keypoints is None:
        return None
    return [float(v) for joint in keypoints for v in joint]


def _records_from_json(path: str, raw: bytes) -> list[dict]:
    """One BRACE segment JSON -> flat rows. Path encodes year/video/segment.

    BRACE quirks (verified against the v1.0 release): segment files are named
    `<video>_<start>-<end>_<move>.json.json` (double extension), and each frame is
    keyed by the image path `<video>/img-XXXXXX.png` rather than a bare integer.
    """
    parts = Path(path).parts
    year = parts[-3] if len(parts) >= 3 else ""
    video_id = parts[-2] if len(parts) >= 2 else ""
    segment = Path(path).name.split(".json")[0]  # strip the doubled .json.json
    move = segment.rsplit("_", 1)[-1]  # toprock | footwork | powermove
    data = json.loads(raw)
    rows = []
    for frame_id, payload in data.items():
        rows.append(
            {
                "year": year,
                "video_id": video_id,
                "segment": segment,
                "move": move,
                # key is "<video>/img-005698.png" -> integer frame index 5698.
                "frame": int(Path(frame_id).stem.rsplit("-", 1)[-1]),
                # COCO-17 flattened row-major to a dense length-51 [x,y,score,...]
                # list (reshape(-1, 17, 3) to recover); flat = clean parquet round-trip
                # and fast bulk ops vs. ragged object arrays. box is (x,y,w,h,score).
                "keypoints": _flatten(payload.get("keypoints")),
                "box": payload.get("box"),
            }
        )
    return rows


def compact(zip_bytes: bytes) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        names = [n for n in zf.namelist() if n.endswith(".json")]
        if not names:
            print("!! no .json found in archive — is this the keypoints zip?", file=sys.stderr)
            return 0
        for n in names:
            rows.extend(_records_from_json(n, zf.read(n)))
    if not rows:
        return 0
    df = pd.DataFrame(rows)
    # Shard by year -> a few parquet files, each comfortably under 100 MB.
    n = 0
    for year, chunk in df.groupby("year"):
        dest = OUT / f"brace_{year or 'all'}.parquet"
        chunk.reset_index(drop=True).to_parquet(dest, compression="zstd")
        size_mb = dest.stat().st_size / 1e6
        print(f"  wrote {dest.name}: {len(chunk):,} frames, {size_mb:.1f} MB")
        n += len(chunk)
    return n


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--zip", type=Path, help="use a pre-downloaded keypoints zip")
    args = ap.parse_args()

    if args.zip:
        print(f"reading {args.zip} ...")
        data = args.zip.read_bytes()
    else:
        print(f"downloading {KEYPOINTS_URL} ...")
        resp = requests.get(KEYPOINTS_URL, timeout=120)
        if resp.status_code != 200:
            print(
                f"!! HTTP {resp.status_code}. The release asset URL may have changed.\n"
                f"   Check https://github.com/dmoltisanti/brace/releases, download the\n"
                f"   keypoints zip, then re-run:  python scripts/fetch_brace.py --zip <file>",
                file=sys.stderr,
            )
            return 1
        data = resp.content

    total = compact(data)
    print(f"done — {total:,} frames compacted into {OUT.relative_to(REPO)}/")
    return 0 if total else 1


if __name__ == "__main__":
    raise SystemExit(main())
