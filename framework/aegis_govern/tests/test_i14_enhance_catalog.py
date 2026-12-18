"""I14：ENHANCE_CATALOG 播种 · 托付表态 · ops/release WARN · 关闭态零回归。"""

from __future__ import annotations

from pathlib import Path

from aegis_govern.cli.agent_cmd import cmd_agent_enable, cmd_agent_probe
from aegis_govern.cli.init_cmd import init_project
from aegis_govern.core.agent_track.delivery import check_delivery
from aegis_govern.core.agent_track.decline import decline_row
from aegis_govern.core.agent_track.loop_nav import compute_agent_next, format_agent_next
from aegis_govern.core.agent_track.matrix import (
    ENHANCE_CATALOG,
    enhance_catalog_gaps,
    enhance_catalog_ids,
    enhance_stated,
    ensure_skeleton_matrix,
    load_matrix,
    ops_release_decline_warnings,
    save_matrix,
    unstated_enhance_ids,
)
from aegis_govern.core.agent_track.probes import probe
from aegis_govern.core.agent_track.stamps import AgentGateStamps
from aegis_govern.core.agent_track.state import write_agent_state
from aegis_govern.core.loop import compute_next
from aegis_govern.core.project import ProjectContext


def test_enhance_catalog_matches_doc_count() -> None:
    ids = enhance_catalog_ids()
    assert len(ids) == 10
    assert "ops.hooks_ready" in ids
    assert "release.canary_rollback" in ids
    assert len({rid for rid, _ in ENHANCE_CATALOG}) == len(ids)


def test_enable_seeds_full_enhance_catalog(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    data = load_matrix(ctx)
    gaps = enhance_catalog_gaps(data)
    assert gaps == []
    enhance_rows = [
        r
        for r in data["rows"]
        if isinstance(r, dict) and r.get("class") == "enhance"
    ]
    assert {str(r["id"]) for r in enhance_rows} >= set(enhance_catalog_ids())
    assert all(str(r.get("status")) == "absent" for r in enhance_rows)


def test_skeleton_idempotent_preserves_status(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    data = load_matrix(ctx)
    for row in data["rows"]:
        if isinstance(row, dict) and row.get("id") == "ops.hooks_ready":
            row["status"] = "declined"
            row["decline_phrase"] = "暂不需要"
    save_matrix(ctx, data)
    ensure_skeleton_matrix(ctx, profile="slim")
    data2 = load_matrix(ctx)
    hooks = next(r for r in data2["rows"] if r.get("id") == "ops.hooks_ready")
    assert hooks["status"] == "declined"
    assert enhance_catalog_gaps(data2) == []


def test_legacy_matrix_backfill_on_ensure(tmp_path: Path) -> None:
    """旧仓仅 hooks_ready → 补种后目录齐全且不丢旧行。"""
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    data = load_matrix(ctx)
    data["rows"] = [
        r
        for r in data["rows"]
        if isinstance(r, dict)
        and (
            r.get("class") == "core"
            or r.get("id") == "ops.hooks_ready"
        )
    ]
    save_matrix(ctx, data)
    assert "ops.slo" in enhance_catalog_gaps(load_matrix(ctx))
    ensure_skeleton_matrix(ctx, profile="slim")
    assert enhance_catalog_gaps(load_matrix(ctx)) == []


def test_enhance_absent_blocks_stated() -> None:
    data = {
        "rows": [
            {"id": "ops.slo", "class": "enhance", "segment": "delivery", "status": "absent"},
        ]
    }
    assert any("ops.slo" in e for e in enhance_stated(data))
    assert unstated_enhance_ids(data) == ["ops.slo"]


def test_ops_release_declined_warns_not_eval() -> None:
    data = {
        "rows": [
            {"id": "ops.slo", "class": "enhance", "status": "declined"},
            {"id": "release.canary_rollback", "class": "enhance", "status": "declined"},
            {"id": "ops.hooks_ready", "class": "enhance", "status": "declined"},
            {"id": "eval.four_layer", "class": "enhance", "status": "declined"},
        ]
    }
    warns = ops_release_decline_warnings(data)
    assert len(warns) == 3
    assert any("I3" in w for w in warns)
    assert any("ops.slo" in w for w in warns)
    assert any("release.canary_rollback" in w for w in warns)
    assert not any("eval.four_layer" in w for w in warns)
    assert enhance_stated(data) == []


def test_check_delivery_all_declined_passes_with_warns(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)

    data = load_matrix(ctx)
    for row in data["rows"]:
        if not isinstance(row, dict):
            continue
        if row.get("class") == "core":
            row["status"] = "valid"
        elif row.get("class") == "enhance":
            row["status"] = "declined"
            row["decline_phrase"] = "暂不需要"
    save_matrix(ctx, data)

    # 自上游写到 eval（上游会失效下游，故 eval 必须最后写）
    for seg in ("inventory", "contract", "runtime", "eval"):
        AgentGateStamps(ctx).write_stamp(seg, evidence_paths=[])

    bundle = "b-i14"
    write_agent_state(
        ctx,
        {"agents_bound": "true", "bundle": bundle, "segment": "delivery"},
    )
    (ctx.agent_pipeline_dir / "eval" / "reports").mkdir(parents=True, exist_ok=True)
    (ctx.agent_pipeline_dir / "eval" / "reports" / "t.md").write_text(
        f"bundle: {bundle}\nconclusion: 通过\n", encoding="utf-8"
    )
    (ctx.agent_pipeline_dir / "verify").mkdir(parents=True, exist_ok=True)
    (ctx.agent_pipeline_dir / "verify" / "verify-1.md").write_text(
        f"bundle: {bundle}\nconclusion: 通过\n", encoding="utf-8"
    )

    errors, warnings = check_delivery(ctx)
    assert errors == [], errors
    assert warnings, "ops/release declined 须 WARN"
    assert any("hooks_ready" in w for w in warnings)


def test_check_delivery_absent_enhance_fails(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    data = load_matrix(ctx)
    for row in data["rows"]:
        if isinstance(row, dict) and row.get("class") == "core":
            row["status"] = "valid"
    # enhance 保持 absent
    save_matrix(ctx, data)
    AgentGateStamps(ctx).write_stamp("eval", evidence_paths=[])
    write_agent_state(ctx, {"agents_bound": "true", "bundle": "b1"})
    (ctx.agent_pipeline_dir / "eval" / "reports").mkdir(parents=True, exist_ok=True)
    (ctx.agent_pipeline_dir / "eval" / "reports" / "t.md").write_text(
        "bundle: b1\nconclusion: 通过\n", encoding="utf-8"
    )
    (ctx.agent_pipeline_dir / "verify").mkdir(parents=True, exist_ok=True)
    (ctx.agent_pipeline_dir / "verify" / "verify-1.md").write_text(
        "bundle: b1\nconclusion: 通过\n", encoding="utf-8"
    )
    errors, _warnings = check_delivery(ctx)
    assert any("enhance 未表态" in e for e in errors)


def test_decline_ops_slo(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    errs = decline_row(ctx, "ops.slo", phrase="暂不需要")
    assert errs == []
    row = next(r for r in load_matrix(ctx)["rows"] if r.get("id") == "ops.slo")
    assert row["status"] == "declined"


def test_probe_reports_unstated(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    info = probe(ctx)
    assert info["enhance_catalog_size"] == 10
    assert info["enhance_unstated_count"] == 10
    assert "ops.slo" in info["enhance_unstated_ids"]


def test_delivery_next_tip_mentions_unstated(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    cmd_agent_enable(ctx, profile="slim")
    ctx = ProjectContext.from_root(ctx.root)
    for seg in ("inventory", "contract", "runtime", "eval"):
        AgentGateStamps(ctx).write_stamp(seg, evidence_paths=[])
    nxt = compute_agent_next(ctx)
    assert nxt.stage == "delivery"
    assert "enhance" in nxt.why.lower() or "表态" in nxt.why
    text = format_agent_next(ctx, nxt)
    assert "未表态" in text


def test_disabled_traditional_unaffected(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    assert ctx.ai_native_enabled is False
    nxt = compute_next(ctx)
    assert nxt.stage == "materials"
    assert cmd_agent_probe(ctx) == 2
