"""agent_workflow_state.md 读写与伪造校验（I6）。"""

from __future__ import annotations

import re
from pathlib import Path

from aegis_govern.core.project import ProjectContext

SEGMENT_ORDER = ("inventory", "contract", "runtime", "eval", "delivery")
VALID_AGENTS = frozenset({"ai_native", "ai_test", "ai_verify"})

# segment 合法所需的上游 stamp 文件名
_SEGMENT_REQUIRES_STAMP: dict[str, str | None] = {
    "inventory": None,
    "contract": "inventory.ok",
    "runtime": "contract.ok",
    "eval": "runtime.ok",
    "delivery": "eval.ok",
}


def parse_agent_state(text: str) -> dict[str, str]:
    """逐行解析；冒号后只用 [ \\t]*，禁止 \\s 吞掉换行（否则 empty 字段会吞并下一行）。"""
    out: dict[str, str] = {}
    keys = (
        "segment",
        "agent",
        "bundle",
        "step",
        "selection_hash",
        "track",
        "agents_bound",
    )
    for line in text.splitlines():
        for key in keys:
            m = re.match(rf"^{key}:[ \t]*(.*)$", line)
            if not m:
                continue
            value = m.group(1).strip()
            if value and value.lower() not in ("null", "none", "~", "-", "—"):
                out[key] = value
            break
    return out


def read_agent_state(ctx: ProjectContext) -> dict[str, str]:
    path = ctx.agent_state_file
    if not path.is_file():
        return {}
    return parse_agent_state(path.read_text(encoding="utf-8"))


def write_agent_state(ctx: ProjectContext, fields: dict[str, str]) -> Path:
    path = ctx.agent_state_file
    path.parent.mkdir(parents=True, exist_ok=True)
    cur = read_agent_state(ctx)
    cur.update({k: str(v) for k, v in fields.items() if v is not None})
    lines = [
        "---",
        f"segment: {cur.get('segment', 'inventory')}",
        f"agent: {cur.get('agent', 'ai_native')}",
        f"bundle: {cur.get('bundle', '')}",
        f"step: {cur.get('step', '1')}",
        f"selection_hash: {cur.get('selection_hash', '')}",
        f"track: {cur.get('track', 'ai-native')}",
        f"agents_bound: {cur.get('agents_bound', 'false')}",
        "---",
        "",
        "# Agent workflow state (machine-readable; do not forge segment)",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def _stamp_exists(ctx: ProjectContext, name: str) -> bool:
    return (ctx.agent_gates_dir / name).is_file()


def validate_agent_workflow_state_content(
    ctx: ProjectContext, text: str
) -> list[str]:
    """禁止手写抬升 segment 越过已持 stamp（对齐传统 workflow_state 校验）。"""
    errors: list[str] = []
    new_state = parse_agent_state(text)
    segment = (new_state.get("segment") or "inventory").strip().lower()
    if segment not in SEGMENT_ORDER:
        errors.append(
            f"绝对门禁：agent_workflow_state.segment 非法 — {segment!r}；"
            f"允许: {', '.join(SEGMENT_ORDER)}"
        )
        return errors

    agent = (new_state.get("agent") or "").strip().lower()
    if agent and agent not in VALID_AGENTS:
        errors.append(
            f"绝对门禁：agent_workflow_state.agent 非法 — {agent!r}；"
            f"允许: {', '.join(sorted(VALID_AGENTS))}"
        )

    required = _SEGMENT_REQUIRES_STAMP.get(segment)
    if required and not _stamp_exists(ctx, required):
        errors.append(
            f"绝对门禁：segment={segment} 需要 {required} — "
            f"禁止手写抬升；须 {ctx.cli_name} gate agent-* 推进"
        )

    bound = (new_state.get("agents_bound") or "").strip().lower()
    if bound and bound not in ("true", "false"):
        errors.append(
            f"绝对门禁：agents_bound 须为 true|false — 得到 {bound!r}"
        )

    step_raw = new_state.get("step", "1")
    try:
        int(step_raw or "1")
    except ValueError:
        errors.append(f"绝对门禁：agent_workflow_state.step 非法 — {step_raw!r}")

    return errors
