"""DuckDB read-lens over the committed keypoint parquet.

Pandas pulls everything into memory; DuckDB lets an experiment slice, filter, and
aggregate the BRACE shards with SQL straight off disk — the enabler for many fast
iterations without a server or a remote bucket. The git parquet stays the source
of truth; this is only a read-optimized view over it.

    from breaking_lab import keypoint_db
    con = keypoint_db("data/keypoints")
    con.sql("SELECT year, count(*) FROM keypoints GROUP BY year ORDER BY year")
"""

from __future__ import annotations

from pathlib import Path

import duckdb

# Columns the empty view must expose so the dashboard boots green before fetch.
_EMPTY_VIEW = (
    "CREATE VIEW keypoints AS SELECT "
    "NULL::VARCHAR AS year, NULL::VARCHAR AS video_id, NULL::VARCHAR AS segment, "
    "NULL::VARCHAR AS move, NULL::BIGINT AS frame, NULL AS keypoints, NULL AS box "
    "WHERE false"
)


def keypoint_db(parquet_dir: str | Path) -> duckdb.DuckDBPyConnection:
    """In-memory DuckDB with the keypoint shards exposed as a `keypoints` view.

    Returns a connection whose `keypoints` view is empty (typed) when nothing has
    been fetched yet, so queries and the dashboard work before `make fetch`.
    """
    parquet_dir = Path(parquet_dir)
    con = duckdb.connect()  # in-memory; the parquet on disk is the durable store
    shards = sorted(parquet_dir.glob("*.parquet")) if parquet_dir.exists() else []
    if shards:
        glob = (parquet_dir / "*.parquet").as_posix()
        con.execute(f"CREATE VIEW keypoints AS SELECT * FROM read_parquet('{glob}')")
    else:
        con.execute(_EMPTY_VIEW)
    return con
