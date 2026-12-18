"""AI Native 可选轨道（机制同构、形态异构；默认关闭不伤传统轨）。

作用：覆盖账本 · Agent 独闸 · 五段生命周期控制力。
业务关联：AI-NATIVE-TRACK.md v1.4。
上游：ProjectContext.ai_native_* · CLI agent/gate agent-*。
下游：.agent_gates · _agent_pipeline 产物 · EvidenceChain。
"""

from __future__ import annotations

from aegis_govern.core.agent_track.isolation import is_ai_native_enabled

__all__ = ["is_ai_native_enabled"]
