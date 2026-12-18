"""写路径策略（PolicyEngine / Hook / MCP gate_check 共用底层规则）。

注意：宿主入口必须经 PolicyEngine.evaluate_*（halt/trust/radius/HITL/PDR），
禁止单独用本模块作为最终门禁。

作用：policy 模块职责（见同目录 README）。
业务关联：Aegis 控制面 · 步步流 / PolicyEngine / evidence。
上游：PolicyEngine · hooks · adapters。
下游：stamp/gate 校验结果。
"""

from __future__ import annotations

from dataclasses import dataclass

from aegis_govern.core.gate.stamps import GateStamps, format_gate_errors
from aegis_govern.core.project import ProjectContext

_AGENT_EVIDENCE_SEGS = (
    "/inventory/",
    "/intent/",
    "/semantic/",
    "/contracts/",
    "/catalog/",
    "/runtime/",
    "/runs/",
    "/eval/",
    "/verify/",
    "/bundles/",
    "/declines/",
    "/step-stop/",
)


@dataclass(frozen=True)
class WriteDecision:
    allowed: bool
    reason: str
    required_stamp: str | None = None


class WritePolicy:
    def __init__(self, ctx: ProjectContext) -> None:
        self.ctx = ctx
        self.stamps = GateStamps(ctx)
        self.pipeline_prefix = f"{ctx.pipeline_relpath}/"
        self.agent_prefix = f"{ctx.agent_pipeline_relpath}/"

    def norm_path(self, raw: str) -> str:
        p = raw.replace("\\", "/").lstrip("./")
        try:
            return str((__import__("pathlib").Path(p)).as_posix())
        except OSError:
            return p

    def is_under_agent_pipeline(self, path: str) -> bool:
        return path.startswith(self.agent_prefix)

    def is_always_ok(self, path: str) -> bool:
        pol = self.ctx.path_policy
        if path in pol.always_ok_files:
            return True
        # I10：enabled 时 agent 树不得被「任意 .md」旁路
        if path.endswith(".md") and not path.startswith(self.pipeline_prefix):
            if self.ctx.ai_native_enabled and self.is_under_agent_pipeline(path):
                return False
            return True
        return any(path.startswith(p) for p in pol.always_ok_prefixes)

    def is_gate_stamp_path(self, path: str) -> bool:
        return path.startswith(f"{self.pipeline_prefix}.gates/")

    def is_agent_gate_stamp_path(self, path: str) -> bool:
        return path.startswith(f"{self.agent_prefix}.agent_gates/")

    def is_workflow_state_path(self, path: str) -> bool:
        return path == f"{self.pipeline_prefix}workflow_state.md"

    def is_agent_workflow_state_path(self, path: str) -> bool:
        return path == f"{self.agent_prefix}agent_workflow_state.md"

    def is_materials_draft_path(self, path: str) -> bool:
        return (
            path.startswith(self.pipeline_prefix)
            and "/plan/materials-" in path
            and path.endswith(".md")
        )

    def is_pipeline_evidence_path(self, path: str) -> bool:
        if not path.startswith(self.pipeline_prefix):
            return False
        if self.is_gate_stamp_path(path) or self.is_workflow_state_path(path):
            return False
        return any(
            seg in path
            for seg in ("/plan/", "/test/", "/verify/", "/pm/", "/step-stop/", "/summary/")
        )

    def is_agent_evidence_path(self, path: str) -> bool:
        if not self.is_under_agent_pipeline(path):
            return False
        if self.is_agent_gate_stamp_path(path) or self.is_agent_workflow_state_path(path):
            return False
        if path.endswith("/coverage.matrix.yaml") or path.endswith("coverage.matrix.yaml"):
            return True
        return any(seg in path for seg in _AGENT_EVIDENCE_SEGS)

    def is_test_path(self, path: str) -> bool:
        pol = self.ctx.path_policy
        return any(path.startswith(p) for p in pol.test_prefixes)

    def is_business_path(self, path: str) -> bool:
        pol = self.ctx.path_policy
        if not any(path.endswith(ext) for ext in pol.business_extensions):
            return False
        return any(path.startswith(p) for p in pol.business_prefixes)

    def _check_agent_write(
        self, path: str, *, agent: str | None = None
    ) -> WriteDecision:
        """enabled 时 agent 树判决（须先于 always_ok — I6/I9/I10）。"""
        if self.is_agent_gate_stamp_path(path):
            return WriteDecision(
                False,
                f"禁止 Agent 写 agent stamp；仅 {self.ctx.cli_name} gate agent-* "
                f"可写 .agent_gates/*",
                "gate_cli_only",
            )
        if self.is_agent_workflow_state_path(path):
            return WriteDecision(True, "agent_workflow_state_edit_deferred")
        if self.is_agent_evidence_path(path):
            role = (agent or "").strip().lower()
            if "/eval/" in path:
                if role in ("ai_test", "test"):
                    return WriteDecision(True, "ai_test_evidence")
                return WriteDecision(
                    False, "eval/ 仅 AI-Test（ai_test）可写", "agent_role"
                )
            if "/verify/" in path:
                if role in ("ai_verify", "verify"):
                    return WriteDecision(True, "ai_verify_evidence")
                return WriteDecision(
                    False, "verify/ 仅 AI-Verify（ai_verify）可写", "agent_role"
                )
            if role in ("ai_test", "ai_verify"):
                return WriteDecision(
                    False, "该路径属 AI-Native 证据段；Test/Verify 禁止", "agent_role"
                )
            return WriteDecision(True, "ai_native_evidence")
        return WriteDecision(True, "agent_pipeline_other")

    def check_write(self, path: str, *, agent: str | None = None) -> WriteDecision:
        path = self.norm_path(path)

        # I10 选项 A：enabled 时 agent 前缀先于 always_ok
        if self.ctx.ai_native_enabled and self.is_under_agent_pipeline(path):
            return self._check_agent_write(path, agent=agent)

        if self.is_always_ok(path):
            return WriteDecision(True, "always_ok")
        if self.is_gate_stamp_path(path):
            return WriteDecision(
                False,
                f"禁止 Agent 写 stamp；仅 {self.ctx.cli_name} gate 可写 .gates/*",
                "gate_cli_only",
            )
        if self.is_materials_draft_path(path):
            return WriteDecision(True, "materials_draft")
        if self.is_pipeline_evidence_path(path):
            if agent == "test" and "/test/" in path:
                return WriteDecision(True, "test_evidence")
            if agent == "verify" and "/verify/" in path:
                return WriteDecision(True, "verify_evidence")
            if agent == "pm" and "/pm/" in path:
                return WriteDecision(True, "pm_evidence")
            if agent in (None, "dev") and any(
                x in path for x in ("/plan/", "/step-stop/", "/summary/")
            ):
                return WriteDecision(True, "dev_evidence")
            return WriteDecision(True, "pipeline_evidence")

        state = self.stamps.read_workflow_state()
        if self.is_workflow_state_path(path):
            return WriteDecision(True, "workflow_state_edit_deferred")

        if self.is_test_path(path):
            if agent == "test":
                errs = self.stamps.validate_plan_stamp()
                if errs:
                    return WriteDecision(False, format_gate_errors(errs), "plan.ok")
                return WriteDecision(True, "test_agent")
            return WriteDecision(False, "Test Agent 专属 tests/**；其他角色禁止", "agent_role")

        if self.is_business_path(path):
            try:
                step = int(state.get("step", "1") or "1")
            except ValueError:
                step = 1
            errs = self.stamps.validate_code_stamp(step=step)
            if errs:
                return WriteDecision(False, format_gate_errors(errs), "code.ok")
            if agent == "test":
                return WriteDecision(False, "Test 禁止写业务实现", "agent_role")
            return WriteDecision(True, "business_ok")

        return WriteDecision(True, "unclassified_path")

    def check_workflow_state_edit(self, new_text: str) -> WriteDecision:
        errs = self.stamps.validate_workflow_state_content(new_text)
        if errs:
            return WriteDecision(False, format_gate_errors(errs), "stamp_chain")
        return WriteDecision(True, "workflow_state_ok")

    def check_agent_workflow_state_edit(self, new_text: str) -> WriteDecision:
        from aegis_govern.core.agent_track.state import (
            validate_agent_workflow_state_content,
        )

        errs = validate_agent_workflow_state_content(self.ctx, new_text)
        if errs:
            return WriteDecision(False, format_gate_errors(errs), "agent_stamp_chain")
        return WriteDecision(True, "agent_workflow_state_ok")
