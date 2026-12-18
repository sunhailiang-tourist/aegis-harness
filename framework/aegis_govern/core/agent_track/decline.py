"""enhance 拒辞（core 一律拒绝）。"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from aegis_govern.core.agent_track.matrix import load_matrix, save_matrix
from aegis_govern.core.project import ProjectContext

ALLOWED_PHRASES_PREFIX = ("暂不需要", "不用", "本轨加强跳过：")


def decline_row(
    ctx: ProjectContext,
    row_id: str,
    *,
    phrase: str,
    actor: str = "human",
) -> list[str]:
    phrase = (phrase or "").strip()
    if not any(phrase.startswith(p) for p in ALLOWED_PHRASES_PREFIX):
        return [
            "拒辞口令非法；允许: 暂不需要 | 不用 | 本轨加强跳过：<≤20字>"
        ]
    data = load_matrix(ctx)
    found = None
    for row in data.get("rows") or []:
        if isinstance(row, dict) and str(row.get("id")) == row_id:
            found = row
            break
    if found is None:
        return [f"矩阵无此行: {row_id}"]
    if str(found.get("class") or "") == "core":
        return [f"core 行禁止拒辞: {row_id}"]
    if str(found.get("class") or "") != "enhance":
        return [f"仅 enhance 可拒辞: {row_id}"]

    at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    found["status"] = "declined"
    found["decline_phrase"] = phrase
    found["actor"] = actor
    found["at"] = at
    save_matrix(ctx, data)

    log_dir = ctx.agent_pipeline_dir / "declines"
    log_dir.mkdir(parents=True, exist_ok=True)
    line = json.dumps(
        {"id": row_id, "phrase": phrase, "actor": actor, "at": at},
        ensure_ascii=False,
    )
    with (log_dir / "declines.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    return []
