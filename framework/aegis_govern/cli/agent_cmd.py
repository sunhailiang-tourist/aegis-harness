"""aegisctl agent / gate agent-* — AI Native 可选轨（默认关闭）。"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

from aegis_govern.core.agent_track.assets import (
    ensure_code_prefix_scaffold,
    install_ai_native_assets,
)
from aegis_govern.core.agent_track.decline import decline_row
from aegis_govern.core.agent_track.delivery import check_delivery
from aegis_govern.core.agent_track.matrix import (
    ensure_skeleton_matrix,
    load_matrix,
    mark_rows_valid,
    segment_core_ok,
)
from aegis_govern.core.agent_track.probes import probe
from aegis_govern.core.agent_track.run_evidence import has_qualifying_run
from aegis_govern.core.agent_track.state import write_agent_state
from aegis_govern.core.agent_track.stamps import AgentGateStamps
from aegis_govern.core.agent_track.step_chain import require_step_stop
from aegis_govern.core.project import ProjectContext

_SKELETON_DIRS = (
    "inventory",
    "intent",
    "semantic",
    "contracts",
    "catalog",
    "runtime/workflows",
    "step-stop",
    "runs",
    "eval/golden",
    "eval/reports",
    "verify",
    "bundles",
    "declines",
    ".agent_gates",
)


def _ensure_skeleton(ctx: ProjectContext) -> None:
    root = ctx.agent_pipeline_dir
    for rel in _SKELETON_DIRS:
        (root / rel).mkdir(parents=True, exist_ok=True)
    ensure_skeleton_matrix(ctx, profile=ctx.ai_native_profile)
    if not ctx.agent_state_file.is_file():
        write_agent_state(
            ctx,
            {
                "segment": "inventory",
                "agent": "ai_native",
                "bundle": "",
                "step": "1",
                "selection_hash": "",
                "track": "ai-native",
                "agents_bound": "false",
            },
        )


def cmd_agent_enable(ctx: ProjectContext, *, profile: str = "slim") -> int:
    profile = profile if profile in ("slim", "full") else "slim"
    ctx.ai_native_enabled = True
    ctx.ai_native_profile = profile
    _ensure_skeleton(ctx)
    write_agent_state(
        ctx,
        {
            "agents_bound": "true",
            "agent": "ai_native",
            "track": "ai-native",
        },
    )
    # 合并写入 config，保留既有字段
    data: dict = {}
    if ctx.config_file.is_file():
        data = yaml.safe_load(ctx.config_file.read_text(encoding="utf-8")) or {}
    data["ai_native"] = {
        "enabled": True,
        "profile": profile,
        "pipeline_dir": ctx.agent_pipeline_relpath,
        "code_prefix": ctx.ai_native_code_prefix,
    }
    ctx.aegis_dir.mkdir(parents=True, exist_ok=True)
    ctx.config_file.write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    scaffolded = ensure_code_prefix_scaffold(ctx)
    installed = install_ai_native_assets(ctx, overwrite=False)
    print(f"AI Native enabled (profile={profile})")
    print(f"  pipeline: {ctx.agent_pipeline_relpath}/")
    print(f"  code_prefix: {ctx.ai_native_code_prefix}/")
    print(f"  agents_bound: true")
    if scaffolded:
        print(f"  scaffold: {', '.join(scaffolded)}")
    if installed:
        print(f"  assets:   {len(installed)} rules/skills installed")
        for rel in installed[:8]:
            print(f"    + {rel}")
        if len(installed) > 8:
            print(f"    … +{len(installed) - 8} more")
    print(f"  next: {ctx.cli_name} --track ai-native next")
    return 0


def cmd_agent_probe(ctx: ProjectContext) -> int:
    info = probe(ctx)
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0 if info.get("enabled") else 2


def cmd_agent_decline(
    ctx: ProjectContext, row_id: str, *, phrase: str
) -> int:
    if not ctx.ai_native_enabled:
        print("AI Native 未启用 — 先 agent enable", file=sys.stderr)
        return 2
    errs = decline_row(ctx, row_id, phrase=phrase)
    if errs:
        print(errs[0], file=sys.stderr)
        return 1
    print(f"declined {row_id}: {phrase}")
    return 0


def cmd_agent_mark_valid(
    ctx: ProjectContext,
    *,
    row_ids: list[str] | None = None,
    segment: str | None = None,
    evidence: list[str] | None = None,
    include_enhance: bool = False,
) -> int:
    if not ctx.ai_native_enabled:
        print("AI Native 未启用 — 先 agent enable", file=sys.stderr)
        return 2
    updated, errors = mark_rows_valid(
        ctx,
        row_ids=row_ids,
        segment=segment,
        evidence=evidence,
        core_only=not include_enhance,
    )
    for e in errors:
        print(e, file=sys.stderr)
    if not updated:
        print("未更新任何行", file=sys.stderr)
        return 1
    print(f"marked valid ({len(updated)}):")
    for rid in updated:
        print(f"  - {rid}")
    return 0 if not errors else 1


def _require_enabled(ctx: ProjectContext) -> int | None:
    if not ctx.ai_native_enabled:
        print("AI Native 未启用 — 先 aegisctl agent enable", file=sys.stderr)
        return 2
    return None


def _mark_segment_rows_hint(segment: str) -> str:
    return f"请将 coverage.matrix.yaml 中 segment={segment} 的 core 行标为 valid"


def gate_agent_inventory(ctx: ProjectContext) -> int:
    if (rc := _require_enabled(ctx)) is not None:
        return rc
    data = load_matrix(ctx)
    errs = segment_core_ok(data, "inventory")
    if errs:
        print("\n".join(errs), file=sys.stderr)
        print(_mark_segment_rows_hint("inventory"), file=sys.stderr)
        return 1
    AgentGateStamps(ctx).write_stamp(
        "inventory",
        evidence_paths=[f"{ctx.agent_pipeline_relpath}/inventory/selection.yaml"],
    )
    write_agent_state(ctx, {"segment": "contract", "agent": "ai_native"})
    print("Wrote inventory.ok")
    return 0


def gate_agent_contract(ctx: ProjectContext) -> int:
    if (rc := _require_enabled(ctx)) is not None:
        return rc
    stamps = AgentGateStamps(ctx)
    if errs := stamps.has_upstream("contract"):
        print("\n".join(errs), file=sys.stderr)
        return 1
    data = load_matrix(ctx)
    errs = segment_core_ok(data, "contract")
    contracts = ctx.agent_pipeline_dir / "contracts"
    catalog = ctx.agent_pipeline_dir / "catalog" / "entries.yaml"
    has_schema = contracts.is_dir() and any(contracts.glob("*.json"))
    has_catalog = catalog.is_file() and catalog.stat().st_size > 0
    # 骨架矩阵可能暂无 contract.* core 行：此时必须有 schema+catalog 实文件，禁止空成契
    if errs:
        print("\n".join(errs), file=sys.stderr)
        print(_mark_segment_rows_hint("contract"), file=sys.stderr)
        return 1
    if not has_schema:
        print(
            "绝对门禁：contracts/ 下缺少 *.schema.json — 禁止空成契",
            file=sys.stderr,
        )
        return 1
    if not has_catalog:
        print(
            "绝对门禁：缺少 catalog/entries.yaml — 禁止空成契",
            file=sys.stderr,
        )
        return 1
    stamps.write_stamp(
        "contract",
        evidence_paths=[
            f"{ctx.agent_pipeline_relpath}/contracts",
            f"{ctx.agent_pipeline_relpath}/catalog/entries.yaml",
        ],
    )
    write_agent_state(ctx, {"segment": "runtime"})
    print("Wrote contract.ok")
    return 0


def gate_agent_runtime(ctx: ProjectContext) -> int:
    if (rc := _require_enabled(ctx)) is not None:
        return rc
    stamps = AgentGateStamps(ctx)
    if errs := stamps.has_upstream("runtime"):
        print("\n".join(errs), file=sys.stderr)
        return 1
    # I1：先跑后闸
    if not has_qualifying_run(ctx):
        print(
            "绝对门禁：无合格 run（runs/*/trace.json 须含 tokens + bundle_id，"
            "且 bundles/<id>.yaml 存在）— 禁止先盖 runtime.ok（I1）",
            file=sys.stderr,
        )
        return 1
    data = load_matrix(ctx)
    errs = segment_core_ok(data, "runtime")
    if errs:
        # 若至少有 run_sample 意图，仍要求矩阵闭合；否则提示
        print("\n".join(errs), file=sys.stderr)
        print(_mark_segment_rows_hint("runtime"), file=sys.stderr)
        return 1
    stamps.write_stamp(
        "runtime",
        evidence_paths=[f"{ctx.agent_pipeline_relpath}/runs"],
    )
    write_agent_state(ctx, {"segment": "eval"})
    print("Wrote runtime.ok")
    return 0


def gate_agent_step(ctx: ProjectContext, step: int) -> int:
    if (rc := _require_enabled(ctx)) is not None:
        return rc
    errs = require_step_stop(ctx, step)
    if errs:
        print("\n".join(errs), file=sys.stderr)
        return 1
    write_agent_state(ctx, {"step": str(step), "segment": "runtime"})
    print(f"agent-step {step} ok（runtime.ok 保持）")
    return 0


def gate_agent_eval(ctx: ProjectContext) -> int:
    if (rc := _require_enabled(ctx)) is not None:
        return rc
    stamps = AgentGateStamps(ctx)
    if errs := stamps.has_upstream("eval"):
        print("\n".join(errs), file=sys.stderr)
        return 1
    from aegis_govern.core.agent_track.delivery import bundle_reports_ok
    from aegis_govern.core.agent_track.state import read_agent_state

    state = read_agent_state(ctx)
    if (state.get("agents_bound") or "").lower() != "true":
        print("agents_bound != true — 须 agent enable（I2）", file=sys.stderr)
        return 1
    bundle = (state.get("bundle") or "").strip()
    if not bundle:
        print("agent_workflow_state.bundle 为空 — 无法绑定双报告", file=sys.stderr)
        return 1
    errs = bundle_reports_ok(ctx, bundle)
    if errs:
        print("\n".join(errs), file=sys.stderr)
        return 1
    data = load_matrix(ctx)
    core_errs = segment_core_ok(data, "eval")
    if core_errs:
        print("\n".join(core_errs), file=sys.stderr)
        return 1
    stamps.write_stamp(
        "eval",
        evidence_paths=[
            f"{ctx.agent_pipeline_relpath}/eval/reports",
            f"{ctx.agent_pipeline_relpath}/verify",
        ],
    )
    write_agent_state(ctx, {"segment": "delivery"})
    print("Wrote eval.ok")
    return 0


def gate_agent_delivery(ctx: ProjectContext) -> int:
    if (rc := _require_enabled(ctx)) is not None:
        return rc
    errors, warnings = check_delivery(ctx)
    for w in warnings:
        print(w, file=sys.stderr)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    write_agent_state(ctx, {"segment": "delivery"})
    print("agent-delivery OK（无 delivery.ok 文件；阶段门通过）")
    print(f"下一步: {ctx.cli_name} check")
    return 0
