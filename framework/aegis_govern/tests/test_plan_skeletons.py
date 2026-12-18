"""#29 plan/step 填空骨架可过门 + 保存反馈。"""

from __future__ import annotations

from pathlib import Path

from aegis_govern.cli.init_cmd import init_project
from aegis_govern.core.ceremony import set_tier
from aegis_govern.core.gate.step_chain import StepChain
from aegis_govern.core.plan.spec import PlanSpec
from aegis_govern.core.project import FRAMEWORK_ROOT


def _tpl(name: str) -> Path:
    return FRAMEWORK_ROOT / "templates" / "pipeline" / name


def test_plan_v2_skeleton_passes_check_plan(tmp_path: Path) -> None:
    # slim：骨架内嵌 Intent brief 即可（hotfix 推导）
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="hotfix")
    dest = ctx.pipeline_dir / "d" / "plan"
    dest.mkdir(parents=True)
    path = dest / "plan-skel.md"
    path.write_text(_tpl("plan-v2-skeleton.md").read_text(encoding="utf-8"), encoding="utf-8")
    errs = PlanSpec(ctx).check_plan(path)
    assert errs == [], errs


def test_plan_web_lite_skeleton_passes(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="frontend-react", ceremony_tier="hotfix")
    dest = ctx.pipeline_dir / "d" / "plan"
    dest.mkdir(parents=True)
    path = dest / "plan-web.md"
    path.write_text(
        _tpl("plan-web-lite-skeleton.md").read_text(encoding="utf-8"), encoding="utf-8"
    )
    assert PlanSpec(ctx).plan_structure_mode() == "web-lite"
    errs = PlanSpec(ctx).check_plan(path)
    assert errs == [], errs


def test_guided_requires_intent_brief_file(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    dest = ctx.pipeline_dir / "d" / "plan"
    dest.mkdir(parents=True)
    path = dest / "plan-guided.md"
    path.write_text(_tpl("plan-v2-skeleton.md").read_text(encoding="utf-8"), encoding="utf-8")
    errs = PlanSpec(ctx).check_plan(path)
    assert any("intent-brief" in e for e in errs), errs
    brief = dest / "intent-brief-0900-demo.md"
    brief.write_text(_tpl("intent-brief-template.md").read_text(encoding="utf-8"), encoding="utf-8")
    # 模板字段名为空值仍含关键字 — 应过字段机检
    errs2 = PlanSpec(ctx).check_plan(path)
    assert errs2 == [], errs2


def test_density_override_slim_skips_file(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="standard")
    set_tier(ctx, "standard")
    # config 显式 slim 覆盖 standard→guided
    import yaml

    data = yaml.safe_load(ctx.config_file.read_text(encoding="utf-8")) or {}
    data["evidence_density"] = "slim"
    ctx.config_file.write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )
    from aegis_govern.core.perf.cache import invalidate_project

    invalidate_project(ctx)
    dest = ctx.pipeline_dir / "d" / "plan"
    dest.mkdir(parents=True)
    path = dest / "plan-slim.md"
    path.write_text(_tpl("plan-v2-skeleton.md").read_text(encoding="utf-8"), encoding="utf-8")
    assert PlanSpec(ctx).check_plan(path) == []


def test_step_stop_and_verify_skeletons(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal")
    sp = tmp_path / "step-stop.md"
    sp.write_text(_tpl("step-stop-skeleton.md").read_text(encoding="utf-8"), encoding="utf-8")
    vp = tmp_path / "verify.md"
    vp.write_text(_tpl("verify-skeleton.md").read_text(encoding="utf-8"), encoding="utf-8")
    assert StepChain.check_step_stop_ui_gate(sp) == []
    assert StepChain.check_step_stop_runtime_evidence(sp) == []
    assert StepChain.check_step_stop_self_check(sp) == []
    assert StepChain.check_conclusion(vp, require_pass=True) == []


def test_plan_feedback_on_edit(tmp_path: Path) -> None:
    ctx = init_project(tmp_path, profile="minimal", ceremony_tier="hotfix")
    dest = ctx.pipeline_dir / "d" / "plan"
    dest.mkdir(parents=True)
    bad = dest / "plan-bad.md"
    bad.write_text("# nope\n", encoding="utf-8")
    msg = PlanSpec(ctx).feedback_on_edit(ctx.rel(bad))
    assert msg and "FAILED" in msg
    good = dest / "plan-good.md"
    good.write_text(_tpl("plan-v2-skeleton.md").read_text(encoding="utf-8"), encoding="utf-8")
    ok = PlanSpec(ctx).feedback_on_edit(ctx.rel(good))
    assert ok and "OK" in ok
