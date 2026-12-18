"""托付总闸：core 全 valid + eval.ok + I2/I3/I14（无 delivery.ok 文件）。"""

from __future__ import annotations

from pathlib import Path

from aegis_govern.core.agent_track.matrix import (
    all_core_valid,
    enhance_catalog_gaps,
    enhance_stated,
    ensure_skeleton_matrix,
    load_matrix,
    ops_release_decline_warnings,
)
from aegis_govern.core.agent_track.state import read_agent_state
from aegis_govern.core.agent_track.stamps import AgentGateStamps
from aegis_govern.core.project import ProjectContext


def _conclusion_pass(path: Path) -> bool:
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    return "conclusion: 通过" in text or "conclusion:通过" in text


def bundle_reports_ok(ctx: ProjectContext, bundle_id: str) -> list[str]:
    errs: list[str] = []
    if not bundle_id:
        return ["delivery 需要 bundle id（agent_workflow_state.bundle）"]
    reports = list((ctx.agent_pipeline_dir / "eval" / "reports").glob("*"))
    verifies = list((ctx.agent_pipeline_dir / "verify").glob("verify-*.md"))
    test_ok = any(
        _conclusion_pass(p) and bundle_id in p.read_text(encoding="utf-8")
        for p in reports
        if p.is_file()
    )
    verify_ok = any(
        _conclusion_pass(p) and bundle_id in p.read_text(encoding="utf-8")
        for p in verifies
        if p.is_file()
    )
    if not test_ok:
        errs.append(f"缺少同 bundle={bundle_id} 的 AI-Test 通过报告（eval/reports）")
    if not verify_ok:
        errs.append(f"缺少同 bundle={bundle_id} 的 AI-Verify 通过报告（verify/）")
    return errs


def check_delivery(ctx: ProjectContext) -> tuple[list[str], list[str]]:
    """返回 (errors, warnings)。

    I14：幂等补种 ENHANCE_CATALOG（不覆盖已有 status）后再表态检查；
    ops.* / release.* declined → MUST WARN。
    """
    errors: list[str] = []
    warnings: list[str] = []
    stamps = AgentGateStamps(ctx)
    if not stamps.gate_path("eval").is_file():
        errors.append("缺少 eval.ok — 禁止 delivery")

    # 已启用仓补种缺失 enhance 行（append-only）
    ensure_skeleton_matrix(ctx, profile=getattr(ctx, "ai_native_profile", None) or "slim")
    data = load_matrix(ctx)

    gaps = enhance_catalog_gaps(data)
    if gaps:
        errors.append(
            "enhance 目录未播种（I14）: " + ", ".join(gaps) + " — 须 agent enable 补种"
        )

    errors.extend(all_core_valid(data))
    errors.extend(enhance_stated(data))
    warnings.extend(ops_release_decline_warnings(data))

    state = read_agent_state(ctx)
    if (state.get("agents_bound") or "").lower() != "true":
        errors.append("agents_bound != true — 须 agent enable 绑定三角色（I2）")
    bundle = (state.get("bundle") or "").strip()
    errors.extend(bundle_reports_ok(ctx, bundle))

    return errors, warnings
