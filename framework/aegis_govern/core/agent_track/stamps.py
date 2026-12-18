"""AgentGateStamps — 只写 agent_gates_dir（I7）；失效链 + EvidenceChain。"""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from pathlib import Path

from aegis_govern.core.project import ProjectContext

SEGMENTS = ("inventory", "contract", "runtime", "eval")
_DOWNSTREAM: dict[str, tuple[str, ...]] = {
    "inventory": ("contract", "runtime", "eval"),
    "contract": ("runtime", "eval"),
    "runtime": ("eval",),
    "eval": (),
}


def _record_agent_stamp(ctx: ProjectContext, path: Path, kind: str) -> None:
    from aegis_govern.core.pipeline.evidence import EvidenceChain

    if path.is_file():
        EvidenceChain(ctx).append(
            kind=f"agent_stamp:{kind}",
            relpath=ctx.rel(path),
            content=path.read_text(encoding="utf-8"),
        )


def evidence_hash_for_paths(ctx: ProjectContext, relpaths: list[str]) -> str:
    h = hashlib.sha256()
    for rel in sorted(relpaths):
        p = ctx.root / rel
        h.update(rel.encode("utf-8"))
        if p.is_file():
            h.update(p.read_bytes())
        else:
            h.update(b"missing")
    return h.hexdigest()[:16]


class AgentGateStamps:
    def __init__(self, ctx: ProjectContext) -> None:
        self.ctx = ctx

    def gate_path(self, segment: str) -> Path:
        return self.ctx.agent_gates_dir / f"{segment}.ok"

    def parse_stamp(self, path: Path) -> dict[str, str] | None:
        if not path.is_file():
            return None
        out: dict[str, str] = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip()
        return out or None

    def stamp_status(self) -> dict[str, bool]:
        return {s: self.gate_path(s).is_file() for s in SEGMENTS}

    def invalidate_downstream(self, *, through: str) -> None:
        for seg in _DOWNSTREAM.get(through, ()):
            p = self.gate_path(seg)
            if p.is_file():
                p.unlink()

    def write_stamp(
        self,
        segment: str,
        *,
        evidence_paths: list[str] | None = None,
    ) -> Path:
        if segment not in SEGMENTS:
            raise ValueError(f"unknown agent segment: {segment}")
        self.ctx.agent_gates_dir.mkdir(parents=True, exist_ok=True)
        self.invalidate_downstream(through=segment)
        paths = evidence_paths or []
        digest = evidence_hash_for_paths(self.ctx, paths) if paths else "none"
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        path = self.gate_path(segment)
        path.write_text(
            f"segment={segment}\nevidence_hash={digest}\nat={ts}\n",
            encoding="utf-8",
        )
        _record_agent_stamp(self.ctx, path, segment)
        return path

    def has_upstream(self, segment: str) -> list[str]:
        """返回缺失的上游 stamp 错误。"""
        order = list(SEGMENTS)
        if segment not in order:
            return [f"unknown segment {segment}"]
        idx = order.index(segment)
        errs: list[str] = []
        for prev in order[:idx]:
            if not self.gate_path(prev).is_file():
                errs.append(f"缺少上游闸 {prev}.ok")
        return errs
