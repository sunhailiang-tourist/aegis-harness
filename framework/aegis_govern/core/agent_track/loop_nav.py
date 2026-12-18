"""AI Native 轨 next 导航（仅 --track ai-native 时调用）。"""

from __future__ import annotations

from aegis_govern.core.agent_track.matrix import load_matrix, unstated_enhance_ids
from aegis_govern.core.agent_track.state import read_agent_state
from aegis_govern.core.agent_track.stamps import AgentGateStamps
from aegis_govern.core.loop import NextStep
from aegis_govern.core.project import ProjectContext


def _delivery_enhance_tip(ctx: ProjectContext, cli: str) -> str:
    unstated = unstated_enhance_ids(load_matrix(ctx))
    base = f"{cli} agent probe · {cli} agent mark-valid <id> --include-enhance"
    if not unstated:
        return f"{base} · enhance 已表态（或 decline）"
    preview = ", ".join(unstated[:5])
    more = f" …+{len(unstated) - 5}" if len(unstated) > 5 else ""
    return (
        f"{base} · enhance 未表态 {len(unstated)}: {preview}{more} "
        f"（或 {cli} agent decline <id>）"
    )


def format_agent_next(ctx: ProjectContext, nxt: NextStep) -> str:
    """专用头：只展示 agent 段/独闸，不混传统 phase/materials stamps。"""
    st = AgentGateStamps(ctx).stamp_status()
    state = read_agent_state(ctx)
    tip = (
        _delivery_enhance_tip(ctx, ctx.cli_name)
        if nxt.stage == "delivery"
        else f"{ctx.cli_name} agent probe · {ctx.cli_name} agent mark-valid <id>"
    )
    lines = [
        "Aegis AI Native LOOP — next",
        f"  track:   ai-native",
        f"  segment: {state.get('segment') or '—'}",
        f"  agent:   {state.get('agent') or '—'}",
        f"  bundle:  {state.get('bundle') or '—'}",
        f"  bound:   {state.get('agents_bound') or '—'}",
        (
            "  stamps:  "
            f"inv={st.get('inventory')} ctr={st.get('contract')} "
            f"run={st.get('runtime')} eval={st.get('eval')}"
        ),
        "",
        f"  stage:  {nxt.stage}",
        f"  human:  {nxt.human}",
        f"  agent:  {nxt.agent}",
        f"  run:    {nxt.command}",
        f"  why:    {nxt.why}",
        "",
        f"  tip:    {tip}",
    ]
    return "\n".join(lines)


def compute_agent_next(ctx: ProjectContext) -> NextStep:
    cli = ctx.cli_name
    if not ctx.ai_native_enabled:
        return NextStep(
            stage="agent-disabled",
            human="启用 AI Native 轨道",
            agent="【AI-Native模式启动】",
            command=f"{cli} agent enable --profile slim",
            why="ai_native.enabled=false",
        )
    stamps = AgentGateStamps(ctx)
    st = stamps.stamp_status()
    if not st.get("inventory"):
        return NextStep(
            stage="inventory",
            human="API已勾选",
            agent="【AI-Native模式启动】完成盘点",
            command=f"{cli} gate agent-inventory",
            why="无 inventory.ok",
        )
    if not st.get("contract"):
        return NextStep(
            stage="contract",
            human="确认成契",
            agent="落盘 contracts/catalog 后成契",
            command=f"{cli} gate agent-contract",
            why="无 contract.ok",
        )
    if not st.get("runtime"):
        return NextStep(
            stage="runtime",
            human="可以接线",
            agent="先产出合格 run（tokens+bundle），再盖闸",
            command=f"{cli} gate agent-runtime",
            why="无 runtime.ok — I1 须先有合格 run",
        )
    if not st.get("eval"):
        return NextStep(
            stage="eval",
            human="【AI-Test模式启动】/【AI-Verify模式启动】",
            agent="同 bundle 双报告通过后 gate agent-eval",
            command=f"{cli} gate agent-eval",
            why="无 eval.ok",
        )
    unstated = unstated_enhance_ids(load_matrix(ctx))
    why = "四闸已齐 — 跑 delivery 阶段门"
    if unstated:
        why = f"四闸已齐 — delivery 前须表态 enhance（未表态 {len(unstated)}）"
    return NextStep(
        stage="delivery",
        human="可以部署",
        agent="托付检查（无 delivery.ok 文件）；enhance 强制表态可拒辞（I14）",
        command=f"{cli} gate agent-delivery",
        why=why,
    )
