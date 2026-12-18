"""接线多 Step：校验 agent-step-stop 落盘（不清除 runtime.ok）。"""

from __future__ import annotations

from aegis_govern.core.project import ProjectContext


def require_step_stop(ctx: ProjectContext, step: int) -> list[str]:
    stop_dir = ctx.agent_pipeline_dir / "step-stop"
    if not stop_dir.is_dir():
        return [f"缺少 step-stop/ — Step {step} 须落盘 agent-step-stop-*-step{step}.md"]
    matches = list(stop_dir.glob(f"*step{step}.md")) + list(
        stop_dir.glob(f"*-step{step}.md")
    )
    # also accept name containing step{N}
    if not matches:
        matches = [p for p in stop_dir.glob("*.md") if f"step{step}" in p.name]
    if not matches:
        return [f"缺少 Step {step} 的 agent-step-stop 文档"]
    return []
