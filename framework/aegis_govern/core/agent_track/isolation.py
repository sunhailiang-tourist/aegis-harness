"""AI Native 开关查询（只读 ctx，禁止二次解析 yaml — I13）。"""

from __future__ import annotations

from aegis_govern.core.project import ProjectContext


def is_ai_native_enabled(ctx: ProjectContext) -> bool:
    return bool(getattr(ctx, "ai_native_enabled", False))


def agent_pipeline_prefix(ctx: ProjectContext) -> str:
    rel = getattr(ctx, "agent_pipeline_relpath", "_agent_pipeline") or "_agent_pipeline"
    return f"{rel.strip().strip('/')}/"
