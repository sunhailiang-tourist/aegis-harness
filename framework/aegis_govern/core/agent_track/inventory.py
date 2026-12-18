"""API 盘点辅助（勾选仍以人确认为权威）。"""

from __future__ import annotations

from pathlib import Path

import yaml

from aegis_govern.core.project import ProjectContext


def apis_path(ctx: ProjectContext) -> Path:
    return ctx.agent_pipeline_dir / "inventory" / "apis.yaml"


def selection_path(ctx: ProjectContext) -> Path:
    return ctx.agent_pipeline_dir / "inventory" / "selection.yaml"


def load_selection(ctx: ProjectContext) -> list[str]:
    path = selection_path(ctx)
    if not path.is_file():
        return []
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if isinstance(data, dict):
        ids = data.get("api_id") or data.get("apis") or []
        return [str(x) for x in ids] if isinstance(ids, list) else []
    return []
