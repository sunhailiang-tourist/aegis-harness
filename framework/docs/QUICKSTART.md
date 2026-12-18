# QUICKSTART — Aegis Solo（v0.5.2 · 5 分钟就绪）

> **Control Plane ≠ Execution Harness**：Aegis 管能不能写；Cursor/Codex 负责写。  
> 日常四动词：`solo` · `next` · `go` · `check`  
> **陌生人盲测请用**：[STRANGER-BLIND-TEST.md](./STRANGER-BLIND-TEST.md)

## 安装

```bash
# monorepo（推荐，含 pre-commit）
cd aegis-harness
python3 -m venv .venv && source .venv/bin/activate
pip install -e '.[dev]'

# 或发布后：pip install aegis-govern
```

`aegisctl new` / `setup` 会 `git init`；solo 的 `ready`/`check` 需要 `pre-commit`（`.[dev]` 已含）。

## 新建项目

```bash
aegisctl new my-app          # solo+hotfix · git init · 尝试 hookd
cd my-app
aegisctl ready               # 须 Doctor OK、无 BLOCKER
aegisctl solo
```

跳过 daemon：`aegisctl new my-app --no-daemon` 或 `AEGIS_NO_DAEMON=1`。  
**勿** `--no-git`。

## 推进

```bash
aegisctl next                # solo hotfix：materials 阶段可自动 --na
aegisctl go                  # 执行 next（可能是 phase set 或 gate）
aegisctl phase show          # 查看 phase
aegisctl phase set PLANNING  # 「可以继续」——材料齐后常见下一步
aegisctl check               # 提交前硬门
aegisctl drive               # 打印四动词帮助
```

`next` 在 materials 之后若仍提示 `phase set …`，先 `go` 或手动 `phase set`，再继续写 plan / gate。

## Cursor 首次

1. 打开项目  
2. **Settings → MCP → Reload**  
3. 若 hook 未生效：`aegisctl cursor sync` · `aegisctl daemon start`

## 被拦了怎么办

DENY / check FAIL 含：**原因 · FT · 修复命令**。然后：

```bash
aegisctl next
aegisctl trajectory export --denies-only
aegisctl instinct
```

## 前后端（可选）

```bash
aegisctl setup --yes --mode solo --profile fullstack --stack fastapi --stack react-ts .
aegisctl --lane backend next
aegisctl --lane frontend next
```

详见 [HOSTED-CODING.md](./HOSTED-CODING.md) · [../examples/todo-fullstack/WALKTHROUGH.md](../examples/todo-fullstack/WALKTHROUGH.md)

## 三场景

```bash
aegisctl scenario list
aegisctl scenario show hotfix-solo
aegisctl scenario show regulated-delivery   # pack id = finance
```

## Agent 工程轨

默认关闭，不影响上方步步流。五段节奏：盘点 → 成契 → 接线 → 证明 → 托付。  
能力面登记为 `ai_native_track`（见 [CAPABILITY.md](./CAPABILITY.md)）；加强项须表态，可拒辞。

```bash
aegisctl agent enable --profile slim   # 拷贝规则/skills；脚手架 src/agents/ + README
aegisctl --track ai-native next        # 只显示 agent 段/独闸（不混传统 phase）
aegisctl agent mark-valid --segment inventory   # 矩阵 core 标 valid（勿手改 stamp）
aegisctl gate agent-inventory          # 授权词：API已勾选
# … agent-contract → agent-runtime（须先有合格 run）→ agent-eval → agent-delivery
# Agent 实现代码放在 ai_native.code_prefix（默认 src/agents/），证据在 _agent_pipeline/
```

详见 [AI-NATIVE-TRACK.md](./AI-NATIVE-TRACK.md)。

## 更多

- [START-HERE.md](./START-HERE.md) — 日常备忘  
- [CAPABILITY.md](./CAPABILITY.md) — 能力诚实声明  
- [CEREMONY-GUIDE.md](./CEREMONY-GUIDE.md) — hotfix → standard → regulated  
- [PRE-OSS-CHECKLIST.md](./PRE-OSS-CHECKLIST.md) — 开源门禁  

