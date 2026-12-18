# Agent 实现目录（ai_native.code_prefix）

默认路径：`src/agents/`（配置键 `ai_native.code_prefix`）。

- **宿主预制**：Aegis 仓库 `src/agents/` 已预置本说明。
- **新项目**：`aegisctl new` 会建此目录。
- **启用轨道**：`aegisctl agent enable` 幂等补齐（不覆盖已有 README）。

## 用途

- 在此放置 **Agent 业务实现**（工具、handler、workflow 接线代码等）。
- 生命周期证据与闸门仍在仓根 `_agent_pipeline/`（矩阵 · `.agent_gates` · runs/eval）。
- 框架按此前缀约定写域与探针；**不要**把 Agent 实现散落到其它任意 `src/**` 路径。

## 如何接管

1. 在本目录新增包/模块（例如 `echo/`、`handlers/`）。
2. 在 `_agent_pipeline/catalog/entries.yaml` 等产物中引用本前缀下的入口。
3. 启用轨道后走五段：`aegisctl agent enable` → `aegisctl --track ai-native next`。

可改前缀：`.aegis/config.yaml` → `ai_native.code_prefix`。
