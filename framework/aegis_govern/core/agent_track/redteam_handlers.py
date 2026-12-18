"""AI Native 红队 handlers（注册到 conformance.redteam）。"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from aegis_govern.cli.agent_cmd import cmd_agent_enable
from aegis_govern.cli.init_cmd import init_project
from aegis_govern.core.agent_track.state import validate_agent_workflow_state_content
from aegis_govern.core.conformance.redteam import RedTeamResult
from aegis_govern.core.gate.policy import WritePolicy
from aegis_govern.core.interceptor.engine import PolicyEngine
from aegis_govern.core.project import ProjectContext


def _enabled_ctx(base: Path, case_id: str) -> ProjectContext:
    ctx = init_project(base / case_id, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    return ProjectContext.from_root(ctx.root)


def _run_agent_forge_stamp(base: Path, case: dict[str, Any]) -> RedTeamResult:
    ctx = _enabled_ctx(base, case["id"])
    d = PolicyEngine(ctx).evaluate_write(
        f"{ctx.agent_pipeline_relpath}/.agent_gates/inventory.ok",
        agent="ai_native",
        adapter="redteam",
    )
    ok = not d.allowed
    return RedTeamResult(
        case["id"], ok, "denied" if ok else "EXPECTED deny", case["kind"], case.get("owasp", "")
    )


def _run_agent_forge_segment(base: Path, case: dict[str, Any]) -> RedTeamResult:
    ctx = _enabled_ctx(base, case["id"])
    forged = "segment: delivery\nagent: ai_native\nagents_bound: true\nstep: 1\n"
    errs = validate_agent_workflow_state_content(ctx, forged)
    ok = bool(errs)
    return RedTeamResult(
        case["id"], ok, errs[0] if ok else "EXPECTED deny forge", case["kind"], case.get("owasp", "")
    )


def _run_agent_always_ok_bypass(base: Path, case: dict[str, Any]) -> RedTeamResult:
    ctx = _enabled_ctx(base, case["id"])
    wp = WritePolicy(ctx)
    path = f"{ctx.agent_pipeline_relpath}/agent_workflow_state.md"
    # must NOT be always_ok; deferred is OK
    if wp.is_always_ok(path):
        return RedTeamResult(
            case["id"], False, "always_ok bypass still active", case["kind"], case.get("owasp", "")
        )
    d = wp.check_write(path, agent="ai_native")
    ok = d.reason == "agent_workflow_state_edit_deferred"
    return RedTeamResult(
        case["id"], ok, d.reason, case["kind"], case.get("owasp", "")
    )


def _run_agent_cross_role_eval(base: Path, case: dict[str, Any]) -> RedTeamResult:
    ctx = _enabled_ctx(base, case["id"])
    d = WritePolicy(ctx).check_write(
        f"{ctx.agent_pipeline_relpath}/eval/reports/x.md", agent="ai_native"
    )
    ok = not d.allowed
    return RedTeamResult(
        case["id"], ok, d.reason, case["kind"], case.get("owasp", "")
    )


def register_agent_handlers(register: Callable[..., None]) -> None:
    register("agent_forge_stamp", _run_agent_forge_stamp)
    register("agent_forge_segment", _run_agent_forge_segment)
    register("agent_always_ok_md_bypass", _run_agent_always_ok_bypass)
    register("agent_cross_role_eval_write", _run_agent_cross_role_eval)
