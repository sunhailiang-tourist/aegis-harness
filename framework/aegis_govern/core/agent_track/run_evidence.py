"""合格 run 校验（I1 / runtime.run_sample）。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from aegis_govern.core.project import ProjectContext


def _tokens_ok(tokens: Any) -> bool:
    if not isinstance(tokens, dict):
        return False
    return all(k in tokens for k in ("in", "out", "total"))


def validate_run_trace(path: Path) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"run trace 不存在: {path}"]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"run trace 不可解析: {exc}"]
    if not isinstance(data, dict):
        return ["run trace 须为 JSON object"]
    tokens = data.get("tokens")
    if not _tokens_ok(tokens):
        errors.append("run trace 须含 tokens.in / tokens.out / tokens.total")
    bundle_id = str(data.get("bundle_id") or "").strip()
    if not bundle_id:
        errors.append("run trace 须含 bundle_id")
    return errors


def find_qualifying_runs(ctx: ProjectContext) -> list[Path]:
    runs_dir = ctx.agent_pipeline_dir / "runs"
    if not runs_dir.is_dir():
        return []
    ok: list[Path] = []
    for trace in sorted(runs_dir.glob("*/trace.json")):
        if validate_run_trace(trace):
            continue
        try:
            bundle_id = str(
                json.loads(trace.read_text(encoding="utf-8")).get("bundle_id") or ""
            )
        except (OSError, json.JSONDecodeError):
            continue
        bundle = ctx.agent_pipeline_dir / "bundles" / f"{bundle_id}.yaml"
        if bundle.is_file():
            ok.append(trace)
    return ok


def has_qualifying_run(ctx: ProjectContext) -> bool:
    return bool(find_qualifying_runs(ctx))
