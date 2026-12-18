"""AI Native 轨道：关闭态零回归 · I6/I7/I10/I11/I12 隔离金样。"""

from __future__ import annotations

from pathlib import Path

from aegis_govern.cli.agent_cmd import (
    cmd_agent_enable,
    gate_agent_inventory,
    gate_agent_runtime,
)
from aegis_govern.cli.init_cmd import init_project
from aegis_govern.core.agent_infer import infer_agent_for_path
from aegis_govern.core.agent_track.matrix import load_matrix, save_matrix
from aegis_govern.core.agent_track.state import validate_agent_workflow_state_content
from aegis_govern.core.freeze import kernel_layout_errors
from aegis_govern.core.gate.policy import WritePolicy
from aegis_govern.core.gate.stamps import GateStamps
from aegis_govern.core.interceptor.engine import PolicyEngine
from aegis_govern.core.loop import compute_next
from aegis_govern.core.project import ProjectContext


def _enable_and_valid_inventory(ctx: ProjectContext) -> None:
    cmd_agent_enable(ctx, profile="slim")
    # reload from disk (I13)
    ctx2 = ProjectContext.from_root(ctx.root)
    assert ctx2.ai_native_enabled is True
    data = load_matrix(ctx2)
    for row in data.get("rows") or []:
        if isinstance(row, dict) and row.get("segment") == "inventory" and row.get("class") == "core":
            row["status"] = "valid"
    save_matrix(ctx2, data)


def test_disabled_traditional_next_unchanged(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    assert ctx.ai_native_enabled is False
    nxt = compute_next(ctx)
    assert nxt.stage == "materials"
    assert "gate materials" in nxt.command


def test_disabled_agent_md_still_always_ok(tmp_path: Path) -> None:
    """关闭态：_agent_pipeline 下 .md 仍走 always_ok（不改传统旁路语义）。"""
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    d = WritePolicy(ctx).check_write("_agent_pipeline/agent_workflow_state.md", agent="dev")
    assert d.allowed and d.reason == "always_ok"


def test_i10_always_ok_bypass_blocked_when_enabled(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    # lane 仍是 _aegis_pipeline；agent state 不得 always_ok
    wp = WritePolicy(ctx)
    d = wp.check_write("_agent_pipeline/agent_workflow_state.md", agent="ai_native")
    assert d.reason == "agent_workflow_state_edit_deferred"
    assert not wp.is_always_ok("_agent_pipeline/agent_workflow_state.md")


def test_i6_deny_agent_stamp_write(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    d = PolicyEngine(ctx).evaluate_write(
        "_agent_pipeline/.agent_gates/inventory.ok",
        agent="ai_native",
        adapter="test",
    )
    assert d.allowed is False
    assert "stamp" in d.reason.lower() or "gate" in d.reason.lower()


def test_i7_agent_gates_dir_not_gates_dir(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    assert ctx.agent_gates_dir != ctx.gates_dir
    assert ctx.agent_gates_dir.as_posix().endswith("/_agent_pipeline/.agent_gates")
    assert ctx.gates_dir.as_posix().endswith("/_aegis_pipeline/.gates")


def test_forge_segment_denied(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    forged = "segment: eval\nagent: ai_native\nagents_bound: true\nstep: 1\n"
    errs = validate_agent_workflow_state_content(ctx, forged)
    assert errs and "runtime.ok" in errs[0]


def test_i12_infer_roles(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    assert infer_agent_for_path(ctx, "_agent_pipeline/eval/reports/r.md") == "ai_test"
    assert infer_agent_for_path(ctx, "_agent_pipeline/verify/verify-1.md") == "ai_verify"
    assert infer_agent_for_path(ctx, "_agent_pipeline/inventory/apis.yaml") == "ai_native"


def test_i9_cross_role_eval_write_denied(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    d = WritePolicy(ctx).check_write(
        "_agent_pipeline/eval/reports/x.md", agent="ai_native"
    )
    assert d.allowed is False


def test_runtime_requires_run_i1(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    _enable_and_valid_inventory(ctx)
    ctx = ProjectContext.from_root(ctx.root)
    assert gate_agent_inventory(ctx) == 0
    (ctx.agent_pipeline_dir / "contracts").mkdir(parents=True, exist_ok=True)
    (ctx.agent_pipeline_dir / "contracts" / "a.schema.json").write_text(
        '{"type":"object"}', encoding="utf-8"
    )
    (ctx.agent_pipeline_dir / "catalog").mkdir(parents=True, exist_ok=True)
    (ctx.agent_pipeline_dir / "catalog" / "entries.yaml").write_text(
        "entries: [{id: a}]\n", encoding="utf-8"
    )
    data = load_matrix(ctx)
    for row in data.get("rows") or []:
        if isinstance(row, dict) and row.get("segment") == "contract" and row.get("class") == "core":
            row["status"] = "valid"
    save_matrix(ctx, data)
    from aegis_govern.cli.agent_cmd import gate_agent_contract

    assert gate_agent_contract(ctx) == 0
    data = load_matrix(ctx)
    for row in data.get("rows") or []:
        if isinstance(row, dict) and row.get("segment") == "runtime" and row.get("class") == "core":
            row["status"] = "valid"
    save_matrix(ctx, data)
    # no run yet
    assert gate_agent_runtime(ctx) == 1


def test_traditional_gates_untouched_after_enable(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    st = GateStamps(ctx).stamp_status()
    assert st == {"materials": False, "plan": False, "test": False, "code": False}
    nxt = compute_next(ctx)  # no --track
    assert nxt.stage == "materials"


def test_agent_track_registered_in_freeze(tmp_path: Path) -> None:
    assert kernel_layout_errors() == []


def test_track_ai_native_next(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    nxt = compute_next(ctx, track="ai-native")
    assert nxt.stage == "inventory"
    assert "agent-inventory" in nxt.command


def test_state_parse_empty_fields_do_not_swallow_next_line() -> None:
    from aegis_govern.core.agent_track.state import parse_agent_state

    text = "segment: inventory\nbundle: \nstep: 1\nselection_hash: \ntrack: ai-native\n"
    parsed = parse_agent_state(text)
    assert parsed.get("bundle") in (None, "")
    assert parsed["step"] == "1"
    assert parsed["track"] == "ai-native"


def test_contract_gate_rejects_empty_contracts(tmp_path: Path) -> None:
    from aegis_govern.cli.agent_cmd import gate_agent_contract

    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    _enable_and_valid_inventory(ctx)
    ctx = ProjectContext.from_root(ctx.root)
    assert gate_agent_inventory(ctx) == 0
    # 无 schema/catalog → 必须失败
    assert gate_agent_contract(ctx) == 1


def test_format_agent_next_has_no_traditional_phase_header(tmp_path: Path) -> None:
    from aegis_govern.core.agent_track.loop_nav import format_agent_next

    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    nxt = compute_next(ctx, track="ai-native")
    text = format_agent_next(ctx, nxt)
    assert "AI Native LOOP" in text
    assert "segment:" in text
    assert "inv=" in text
    assert "phase:" not in text
    assert "m=True" not in text and "materials" not in text.lower()


def test_mark_valid_segment_and_assets_on_enable(tmp_path: Path) -> None:
    from aegis_govern.cli.agent_cmd import cmd_agent_mark_valid
    from aegis_govern.core.agent_track.assets import ai_native_rules_present
    from aegis_govern.core.agent_track.matrix import load_matrix

    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    assert cmd_agent_enable(ctx, profile="slim") == 0
    ctx = ProjectContext.from_root(ctx.root)
    assert ai_native_rules_present(ctx)
    assert (ctx.aegis_dir / "cursor" / "rules" / "Aegis-AI-Native.mdc").is_file()
    assert (ctx.aegis_dir / "skills" / "agent-inventory.skill.yaml").is_file()
    # enable 脚手架：默认 code_prefix 目录 + README（可接管落点）
    agents_dir = ctx.root / ctx.ai_native_code_prefix
    assert agents_dir.is_dir()
    assert (agents_dir / "README.md").is_file()
    assert "code_prefix" in (agents_dir / "README.md").read_text(encoding="utf-8")

    rc = cmd_agent_mark_valid(ctx, segment="inventory")
    assert rc == 0
    data = load_matrix(ctx)
    inv_core = [
        r
        for r in data["rows"]
        if r.get("segment") == "inventory" and r.get("class") == "core"
    ]
    assert inv_core and all(r.get("status") == "valid" for r in inv_core)
