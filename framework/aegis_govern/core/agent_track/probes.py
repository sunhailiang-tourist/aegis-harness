"""探路：检测 agent pipeline 骨架是否就绪。"""

from __future__ import annotations

from aegis_govern.core.agent_track.matrix import (
    enhance_catalog_gaps,
    enhance_catalog_ids,
    load_matrix,
    matrix_path,
    unstated_enhance_ids,
)
from aegis_govern.core.project import ProjectContext


def probe(ctx: ProjectContext) -> dict[str, object]:
    pipe = ctx.agent_pipeline_dir
    data = load_matrix(ctx) if matrix_path(ctx).is_file() else None
    rows = (data or {}).get("rows") or []
    unstated = unstated_enhance_ids(data) if data else []
    gaps = enhance_catalog_gaps(data) if data else list(enhance_catalog_ids())
    return {
        "enabled": ctx.ai_native_enabled,
        "pipeline": str(pipe),
        "pipeline_exists": pipe.is_dir(),
        "matrix_exists": matrix_path(ctx).is_file(),
        "gates_dir": str(ctx.agent_gates_dir),
        "state_exists": ctx.agent_state_file.is_file(),
        "row_count": len(rows) if isinstance(rows, list) else 0,
        "profile": ctx.ai_native_profile,
        "code_prefix": ctx.ai_native_code_prefix,
        "code_prefix_exists": (ctx.root / ctx.ai_native_code_prefix).is_dir(),
        # I14
        "enhance_catalog_size": len(enhance_catalog_ids()),
        "enhance_unstated_count": len(unstated),
        "enhance_unstated_ids": unstated,
        "enhance_catalog_gaps": gaps,
    }
