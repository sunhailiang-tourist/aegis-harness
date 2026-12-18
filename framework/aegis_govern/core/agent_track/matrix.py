"""coverage.matrix.yaml 账本。"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from aegis_govern.core.project import ProjectContext

CORE_MIN_IDS = (
    "inventory.domain_mode",
    "inventory.apis",
    "inventory.selection",
    "inventory.summary",
    "intent.kpi_draft",
    "runtime.run_sample",
    "bundle.current",
    "eval.minimal",
    "test.regression",
    "verify.antigreen",
)

# I14：与 AI-NATIVE-TRACK §4.4 目录表单真源对齐（id, segment）；class 一律 enhance
ENHANCE_CATALOG: tuple[tuple[str, str], ...] = (
    ("eval.four_layer", "eval"),
    ("eval.judge_calibration", "eval"),
    ("ops.slo", "delivery"),
    ("ops.chaos", "delivery"),
    ("ops.multitenant_leak_tests", "delivery"),
    ("ops.hooks_ready", "delivery"),
    ("supply.schema_signing", "delivery"),
    ("memory.long_term_advanced", "delivery"),
    ("release.ab_framework", "delivery"),
    ("release.canary_rollback", "delivery"),
)

_CORE_SEGMENT_MAP: dict[str, str] = {
    "inventory.domain_mode": "inventory",
    "inventory.apis": "inventory",
    "inventory.selection": "inventory",
    "inventory.summary": "inventory",
    "intent.kpi_draft": "inventory",
    "semantic.selected": "contract",
    "contract.selected": "contract",
    "catalog.entry.selected": "contract",
    "domain.binding.selected": "contract",
    "runtime.workflow": "runtime",
    "runtime.memory_policy": "runtime",
    "runtime.limits": "runtime",
    "runtime.run_sample": "runtime",
    "bundle.current": "runtime",
    "eval.minimal": "eval",
    "test.regression": "eval",
    "verify.antigreen": "eval",
}

_CORE_SKELETON_EXTRA = (
    "semantic.selected",
    "contract.selected",
    "catalog.entry.selected",
    "domain.binding.selected",
    "runtime.workflow",
    "runtime.memory_policy",
    "runtime.limits",
)


def enhance_catalog_ids() -> tuple[str, ...]:
    return tuple(rid for rid, _seg in ENHANCE_CATALOG)


def _segment_for(rid: str) -> str:
    for eid, seg in ENHANCE_CATALOG:
        if eid == rid:
            return seg
    return _CORE_SEGMENT_MAP.get(rid, "inventory")


def matrix_path(ctx: ProjectContext) -> Path:
    return ctx.agent_pipeline_dir / "coverage.matrix.yaml"


def load_matrix(ctx: ProjectContext) -> dict[str, Any]:
    path = matrix_path(ctx)
    if not path.is_file():
        return {"version": 1, "track": "ai-native", "rows": []}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        return {"version": 1, "track": "ai-native", "rows": []}
    data.setdefault("rows", [])
    return data


def save_matrix(ctx: ProjectContext, data: dict[str, Any]) -> Path:
    path = matrix_path(ctx)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    return path


def rows_by_segment(data: dict[str, Any], segment: str) -> list[dict[str, Any]]:
    return [
        r
        for r in (data.get("rows") or [])
        if isinstance(r, dict) and str(r.get("segment") or "") == segment
    ]


def segment_core_ok(data: dict[str, Any], segment: str) -> list[str]:
    """本段 class=core 行须全部 valid。"""
    errs: list[str] = []
    for row in rows_by_segment(data, segment):
        if str(row.get("class") or "") != "core":
            continue
        status = str(row.get("status") or "absent")
        if status != "valid":
            errs.append(
                f"core 行未闭合: {row.get('id')} status={status}（segment={segment}）"
            )
    return errs


def enhance_stated(data: dict[str, Any]) -> list[str]:
    errs: list[str] = []
    for row in data.get("rows") or []:
        if not isinstance(row, dict):
            continue
        if str(row.get("class") or "") != "enhance":
            continue
        status = str(row.get("status") or "absent")
        if status not in ("valid", "declined", "na"):
            errs.append(f"enhance 未表态: {row.get('id')} status={status}")
    return errs


def unstated_enhance_ids(data: dict[str, Any]) -> list[str]:
    """status 不在 valid|declined|na 的 enhance id（含 absent/draft）。"""
    out: list[str] = []
    for row in data.get("rows") or []:
        if not isinstance(row, dict):
            continue
        if str(row.get("class") or "") != "enhance":
            continue
        status = str(row.get("status") or "absent")
        if status not in ("valid", "declined", "na"):
            out.append(str(row.get("id") or ""))
    return [x for x in out if x]


def enhance_catalog_gaps(data: dict[str, Any]) -> list[str]:
    """I14：目录表有、矩阵无的 id（未播种）。"""
    found = {
        str(r.get("id"))
        for r in (data.get("rows") or [])
        if isinstance(r, dict) and r.get("id")
    }
    return [rid for rid in enhance_catalog_ids() if rid not in found]


def ops_release_decline_warnings(data: dict[str, Any]) -> list[str]:
    """I3/I14：ops.* / release.* declined → MUST WARN。"""
    warnings: list[str] = []
    for row in data.get("rows") or []:
        if not isinstance(row, dict):
            continue
        rid = str(row.get("id") or "")
        if not (rid.startswith("ops.") or rid.startswith("release.")):
            continue
        if str(row.get("status") or "") != "declined":
            continue
        if rid == "ops.hooks_ready":
            warnings.append(
                "WARN: ops.hooks_ready 已拒辞 — 无观测挂钩，生产风险自负（I3）"
            )
        else:
            warnings.append(
                f"WARN: {rid} 已拒辞 — ops/release 加强未落地，生产风险自负（I14）"
            )
    return warnings


def all_core_valid(data: dict[str, Any]) -> list[str]:
    errs: list[str] = []
    for row in data.get("rows") or []:
        if not isinstance(row, dict):
            continue
        if str(row.get("class") or "") != "core":
            continue
        if str(row.get("status") or "") != "valid":
            errs.append(f"core 未 valid: {row.get('id')}")
    return errs


def mark_rows_valid(
    ctx: ProjectContext,
    *,
    row_ids: list[str] | None = None,
    segment: str | None = None,
    evidence: list[str] | None = None,
    core_only: bool = True,
) -> tuple[list[str], list[str]]:
    """将矩阵行标为 valid。返回 (updated_ids, errors)。"""
    data = load_matrix(ctx)
    rows = data.get("rows") or []
    if not isinstance(rows, list):
        return [], ["矩阵 rows 非法"]
    if row_ids is None and segment is None:
        return [], ["须指定 row id 或 --segment"]

    want_ids = set(row_ids) if row_ids is not None else None
    found_ids = {str(r.get("id")) for r in rows if isinstance(r, dict)}
    updated: list[str] = []
    errors: list[str] = []

    if want_ids is not None:
        for rid in sorted(want_ids):
            if rid not in found_ids:
                errors.append(f"矩阵无此行: {rid}")

    for row in rows:
        if not isinstance(row, dict):
            continue
        rid = str(row.get("id") or "")
        seg = str(row.get("segment") or "")
        cls = str(row.get("class") or "")
        if want_ids is not None and rid not in want_ids:
            continue
        if segment is not None and seg != segment:
            continue
        if core_only and cls != "core":
            if want_ids is not None and rid in want_ids:
                errors.append(f"拒绝标记非 core 行: {rid}（用 --include-enhance）")
            continue
        row["status"] = "valid"
        if evidence is not None:
            row["evidence"] = list(evidence)
        updated.append(rid)

    if segment is not None and not updated and not errors:
        errors.append(f"segment={segment} 下无 core 行可标记")
    if updated:
        save_matrix(ctx, data)
    return updated, errors


def ensure_skeleton_matrix(ctx: ProjectContext, *, profile: str = "slim") -> Path:
    """幂等播种 core 骨架 + ENHANCE_CATALOG（I14）；不覆盖已有行 status。"""
    data = load_matrix(ctx)
    existing = {str(r.get("id")) for r in data.get("rows") or [] if isinstance(r, dict)}
    enhance_set = set(enhance_catalog_ids())

    # 成契段 core 必须进骨架，否则 gate agent-contract 会在无矩阵行时被「空 errs」放行
    skeleton_ids = (
        *CORE_MIN_IDS,
        *_CORE_SKELETON_EXTRA,
        *enhance_catalog_ids(),
    )
    added = False
    for rid in skeleton_ids:
        if rid in existing:
            continue
        data.setdefault("rows", []).append(
            {
                "id": rid,
                "class": "enhance" if rid in enhance_set else "core",
                "segment": _segment_for(rid),
                "status": "absent",
                "evidence": [],
            }
        )
        existing.add(rid)
        added = True

    new_profile = f"ai-native-{profile}"
    meta_changed = (
        data.get("version") != 1
        or data.get("track") != "ai-native"
        or data.get("profile") != new_profile
    )
    data["version"] = 1
    data["track"] = "ai-native"
    data["profile"] = new_profile
    path = matrix_path(ctx)
    if not added and not meta_changed and path.is_file():
        return path
    return save_matrix(ctx, data)
