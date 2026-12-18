"""GUIDED-TRACE-UPGRADE P0：evidence_density 推导 + code_prefix。"""

from __future__ import annotations

from pathlib import Path

import yaml

from aegis_govern.cli.init_cmd import init_project
from aegis_govern.core.ceremony import (
    EvidenceDensity,
    resolve_evidence_density,
    set_tier,
)
from aegis_govern.core.perf.cache import invalidate_project
from aegis_govern.core.project import ProjectContext


def test_density_derives_from_ceremony_tier(tmp_path: Path) -> None:
    ctx = init_project(tmp_path / "d1", ceremony_tier="hotfix")
    assert resolve_evidence_density(ctx) == EvidenceDensity.SLIM
    set_tier(ctx, "standard")
    assert resolve_evidence_density(ctx) == EvidenceDensity.GUIDED
    set_tier(ctx, "regulated")
    assert resolve_evidence_density(ctx) == EvidenceDensity.FULL


def test_density_config_override(tmp_path: Path) -> None:
    ctx = init_project(tmp_path / "d2", ceremony_tier="regulated")
    data = yaml.safe_load(ctx.config_file.read_text(encoding="utf-8")) or {}
    data["evidence_density"] = "slim"
    ctx.config_file.write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )
    invalidate_project(ctx)
    assert resolve_evidence_density(ctx) == EvidenceDensity.SLIM


def test_ai_native_code_prefix_roundtrip(tmp_path: Path) -> None:
    ctx = init_project(tmp_path / "d3", ceremony_tier="hotfix")
    assert ctx.ai_native_code_prefix == "src/agents"
    data = yaml.safe_load(ctx.config_file.read_text(encoding="utf-8")) or {}
    data["ai_native"] = {
        "enabled": True,
        "profile": "slim",
        "pipeline_dir": "_agent_pipeline",
        "code_prefix": "src/server/agents",
    }
    ctx.config_file.write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )
    loaded = ProjectContext.from_root(ctx.root)
    assert loaded.ai_native_enabled is True
    assert loaded.ai_native_code_prefix == "src/server/agents"
