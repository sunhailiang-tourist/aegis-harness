# Aegis Harness

[![Package](https://img.shields.io/badge/package-aegis--govern-blue.svg)](./pyproject.toml)
[![CLI](https://img.shields.io/badge/CLI-aegisctl-blue.svg)](./pyproject.toml)
[![Version](https://img.shields.io/badge/version-0.5.2_Alpha-orange.svg)](./framework/docs/CHANGELOG.md)
[![License](https://img.shields.io/badge/License-Apache_2.0-green.svg)](./LICENSE)
[![GitHub](https://img.shields.io/badge/GitHub-aegis--harness-black.svg)](https://github.com/sunhailiang-tourist/aegis-harness)

<p align="center"><b>可靠、强大的单人指挥Agents的强控制AI研发流</b></p>

<div align="center">

| AI 极速 Coding | 全流程可控 | 不黑盒 | 步步可管 | 全流程可回溯 |
|:--------------:|:----------:|:------:|:--------:|:------------:|

</div>

<strong>可控型AI研发框架：有 AI 写码的速度，过程不黑盒：步步可管、行为可回溯，一个人也能跑完可靠研发闭环。</strong>

**同时支持** 全栈业务交付与 Agent 工程入账——同一套控制面，按目标选用：

| | 节奏 | 代码 / 证据落点 |
|--|------|----------------|
| **全栈开发** | 材料 → 规划 → 测试 → Step 实现 → 校验 → 合入 | `src/server` · `src/apps` · `_aegis_pipeline/` · `_web_pipeline/` |
| **Agent** | 盘点 → 成契 → 接线 → 证明 → 托付 | `src/agents/` · `_agent_pipeline/` |

两边都开时：`check` ∧ agent-delivery **合取**。加强项须表态（可拒辞）。  
能力面登记：全栈主链见 HARDENED；Agent 轨为 `ai_native_track`（可跑、须表态；档位见 [CAPABILITY](./framework/docs/CAPABILITY.md)）。

## 内置资深职能

**全栈**（口令与 rules 真源一致）

| 职能 | 做什么 | 会话口令 |
|------|--------|----------|
| **PM** | 需求规划 | `【PM模式启动】` |
| **Dev** | 计划罗盘，拆 Step | `【Dev模式启动】` / 前端 `【WebDev模式启动】` |
| **Test** | 单步测试 | `【Test模式启动】` / `【Test·Step N 验收】` |
| **Verify** | 规则校验 | `【Verify回合】Step N` |

**Agent**（门面名 · 会话口令以 `【AI-*】` 为准）

| 门面名 | 做什么 | 会话口令 |
|--------|--------|----------|
| **Agent** | 盘点 → 成契 → 接线 → 托付（绑定 Test+Verify） | `【AI-Native模式启动】` |
| **Agent-Test** | 评测 | `【AI-Test模式启动】` |
| **Agent-Verify** | 规则校验 | `【AI-Verify模式启动】` |

## 强力反黑盒

| | |
|--|--|
| ✅ **产物落盘** | 每步进仓库，不靠聊天 |
| ✅ **注释过门** | 说不清的改动，`check` 过不了 |
| ✅ **轨迹可复盘** | 相位 / 拒绝 / 修复可回溯 |
| ✅ **写码有闸** | 没授权 / 角色不对 → 直接拦下 |

### 对项目 · 对团队

| 视角 | 你得到什么 |
|------|------------|
| **项目** | 相位与证据写在仓库里；人随时可接手；大需求可拆 Step、前后端分 lane，过程可管 |
| **团队** | AI 交付有强制次序与合入硬门，不是靠自觉；个人也能跑完闭环；可升 `standard` / `regulated` + Pack |
| **管理者** | 范围、依据、谁改了什么可解释、可验收、可追责——管的是「不能瞎干」，不是再堆一个会聊天的 Agent |

**一句话：** 执行型 Harness 把活干完；**Aegis 让托管后的项目在 AI 速度下，仍按资深团队方式：分职、拆步、留证、可审。**

---

## 1. 为什么信得过

Coding Agent 已经很快；大仓更怕的是过程黑盒、幻觉串台、Rules 管不住手。

| | 多数 Coding Agent / 执行 Harness | **Aegis** |
|--|----------------------------------|-----------|
| 侧重 | 让模型**能干**（loop · 工具 · 沙箱） | 让模型**不能瞎干**（分职 · 步步流 · **强制落盘** · 写路径硬闸） |
| 过程 | 会话推进，易黑盒 | 人授权 + 分职，**每步仓库内可见** |
| 出事 | 快，但难追 | 轨迹清晰、可回溯 |
| 合入 | 常靠自觉 / 事后补材料 | **缺环过不了闸；无证合不进** |

业界 Harness 多在**执行侧**；Aegis 是**治理控制面**：能不能写、谁能写、写完有没有证、证落在哪。  
边界真源：[CAPABILITY](./framework/docs/CAPABILITY.md)——不做 agent loop / 自研沙箱 / 模型路由；全栈 stamp 等在 **HARDENED**，Agent 轨 `ai_native_track` 在 **EXPERIMENTAL**（可跑；升 HARDENED 见 I5）。

---

## 2. 五分钟上手

托管 = 把治理装进**你的仓库**。装上之后写码即受闸约束——这是「不黑盒」的前提。

### 安装

```bash
git clone https://github.com/sunhailiang-tourist/aegis-harness.git
cd aegis-harness
python3 -m venv .venv && source .venv/bin/activate
pip install -e '.[dev]'
```

### 新项目 / 老项目（全栈）

```bash
# 新项目
aegisctl new my-app && cd my-app && aegisctl ready && aegisctl solo

# 老项目
cd /path/to/your-existing-project
aegisctl setup --yes --mode solo --profile fullstack \
  --stack fastapi --stack react-ts .
# 或仅治理：aegisctl init --mode solo --profile minimal .
aegisctl ready && aegisctl solo

aegisctl --lane backend next    # src/server/**  · 【Dev模式启动】
aegisctl --lane frontend next   # src/apps/**    · 【WebDev模式启动】
```

迷路只记四动词：`solo` · `next` · `go` · `check`（`drive` 打印帮助）。

### Agent

```bash
aegisctl agent enable --profile slim
aegisctl --track ai-native next
# API已勾选 → 确认成契 → 可以接线 → Agent-Test/Verify → 可以部署
```

实现 `src/agents/` · 证据 `_agent_pipeline/` · 闸 `.agent_gates/`。缺证据不过闸，**不自动伪造**。

### 接入完成标准

- [ ] `ready` / `doctor` 无 BLOCKER
- [ ] 无 `code.ok` 写业务文件被 **DENY**
- [ ] 全栈：至少走通「材料 → plan/intent-brief → Step → Test → Verify」一步并有落盘
- [ ] `check` 可跑（注释不过应红）
- [ ]（若用 Agent）`src/agents/README.md` 在；`--track ai-native next` 有提示；托付前 enhance 已表态

```bash
aegisctl scenario list
aegisctl ceremony set standard
```

详述：[QUICKSTART](./framework/docs/QUICKSTART.md) · [HOSTED-CODING](./framework/docs/HOSTED-CODING.md)

---

## 3. 核心机制（何以强大）

| 机制 | 一句话 |
|------|--------|
| **职能写隔离** | 口令切换；写错目录 DENY——路径策略，不是聊天分身 |
| **计划罗盘 + intent-brief** | 无锁定 plan 不能开工；理解闸先落盘（随 `evidence_density`） |
| **Stamp 垂直链** | 全栈 `materials→plan→test→code→delivery`；Agent 独闸 `.agent_gates/`；仅 CLI 可写 |
| **单 Step 留证** | step-stop → 回归 → verify → `gate step`；下一步须重新授权 |
| **注释 / 提交硬门** | `comments` · `check` / pre-commit / `gate pr` |
| **跨宿主同判决** | Cursor / Claude / Codex / MCP 共用 PolicyEngine |
| **Agent 五段** | 盘点→成契→接线→证明→托付；合格 run + 双报告；enhance 须表态可拒辞 |
| **日常驾驶** | `solo` · `next` · `go` · `check` |

---

## 4. 日常怎么跑

### 4.1 全栈口令

| 角色 | 口令 | 可写 / 禁写 |
|------|------|-------------|
| **PM** | `【PM模式启动】` | ✅ pipeline/pm · 🚫 业务码 |
| **Dev** | `【Dev模式启动】` / `【WebDev模式启动】` | ✅ 须 `code.ok` · 🚫 冒充测/验 |
| **Test** | `【Test模式启动】` / `【Test·Step N 验收】` | ✅ `tests/**` · 🚫 改实现 |
| **Verify** | `【Verify回合】Step N` | ✅ `verify/` · 🚫 业务码 |

授权词：`材料已齐` · `可以继续` · `确认规划` · `可以开始` · `可以提交`。

### 4.2 全栈步步流（每 lane 独立 stamp，不可跳步）

| 序 | 你说 / 动作 | 闸与产物 |
|----|-------------|----------|
| 1 | 材料已齐 | `gate materials` → `materials.ok` |
| 2 | 确认规划 | `gate plan` → `plan.ok`（含 intent-brief） |
| 3 | 测试计划就绪 | `gate test` → `test.ok` |
| 4 | 可以开始 | `gate start --step N` → `code.ok` |
| 5 | Dev 实现 + 注释 | `step-stop-*-step{N}.md` |
| 6 | Test → Verify | 回归 + `verify-*-step{N}.md` → `gate step`（**作废** `code.ok`） |
| 7 | 下一 Step | 重新 `gate start` |
| 8 | 可以提交 | `gate delivery` → `check` → commit |

### 4.3 Agent 五段

| 段 | 授权词 | 闸 | 要点 |
|----|--------|-----|------|
| 盘点 | API已勾选 | `agent-inventory` | `inventory/*` |
| 成契 | 确认成契 | `agent-contract` | `contracts/` · `catalog/` |
| 接线 | 可以接线 | `agent-runtime` | `src/agents/` + **合格 run** |
| 证明 | `【AI-Test/Verify模式启动】` | `agent-eval` | 同 bundle 双报告 |
| 托付 | 可以部署 | `agent-delivery` | enhance 表态 → `check` |

会话口令以 `【AI-*模式启动】` 为准（上表）；召唤 Native 即绑定 Test+Verify。推进：`aegisctl --track ai-native next|go`。

📘 [ONE-PERSON-LOOP](./framework/docs/ONE-PERSON-LOOP.md) · [SH-STEP-FLOW](./framework/docs/SH-STEP-FLOW.md) · [AI-NATIVE-TRACK](./framework/docs/AI-NATIVE-TRACK.md)

---

## 5. 强制落盘真源（查表用）

`{P}` = `_aegis_pipeline`（后端）或 `_web_pipeline`（前端）；日目录 `{P}/<YYYY-MM-DD>/`。Agent 根 `_agent_pipeline/`（仓根一套）。

| 阶段 | 全栈 | Agent |
|------|------|-------|
| 需求 | `{P}/<date>/plan/materials-*.md` · `pm/` | `inventory/apis.yaml` · `selection.yaml` · `summary.md` |
| 规划 | `plan-*.md` · `intent-brief-*.md` | `contracts/*.schema.json` · `catalog/entries.yaml` · `intent/intent-*.md` |
| 实现 | 业务码 + `step-stop/step-stop-*-step{N}.md`（须 `code.ok`） | `src/agents/**` · `runs/<run_id>/trace.json`（后才 `runtime.ok`） |
| 测试 | `tests/**` · `test/test-plan-*.md` · `test-*-step{N}-regression.md` | `eval/plan.md` · `eval/reports/*.md` |
| 验收 | `verify/verify-*-step{N}.md` · `comments`+`check` | `verify/verify-*.md` → `agent-delivery`；`declines/` 可拒辞 |
| 闸/状态 | `{P}/.gates/*.ok` · `workflow_state.md` | `.agent_gates/*.ok` · `agent_workflow_state.md` · `coverage.matrix.yaml` |

按表落盘过闸即可往前；**缺文件不会自动建成「通过」。**

---

## 6. 在 Cursor / Claude Code / Codex

先完成 §2 托管，再开业务仓。口令与步步流相同，差异在钩子：

| 宿主 | 要点 |
|------|------|
| **公共** | `ready` → `solo` → `next`/`go` → `check`；Agent 加 `--track ai-native` |
| **Cursor** | `cursor sync` · `daemon start` · MCP Reload · `protect-paths` |
| **Claude Code** | `.claude/hooks` 同 PolicyEngine |
| **Codex** | `.aegis/codex/aegis_write_gate.py` |

见 [ADAPTERS](./framework/docs/ADAPTERS.md) · [ACTIVATION](./framework/docs/ACTIVATION.md)

---

## 7. 文档与核验

| 我想… | 去哪 |
|-------|------|
| 今天就跑起来 | [QUICKSTART](./framework/docs/QUICKSTART.md) |
| 一人闭环 | [ONE-PERSON-LOOP](./framework/docs/ONE-PERSON-LOOP.md) |
| Agent 五段 / enhance | [AI-NATIVE-TRACK](./framework/docs/AI-NATIVE-TRACK.md) |
| intent-brief / 留痕密度 | [GUIDED-TRACE-UPGRADE](./framework/docs/GUIDED-TRACE-UPGRADE.md) |
| 装进老仓 | [HOSTED-CODING](./framework/docs/HOSTED-CODING.md) |
| 能力边界 | [CAPABILITY](./framework/docs/CAPABILITY.md) |
| 陌生人盲测 | [STRANGER-BLIND-TEST](./framework/docs/STRANGER-BLIND-TEST.md) |

```bash
pytest -q && aegisctl gate conformance && aegisctl freeze status
```

[CONTRIBUTING](./CONTRIBUTING.md) · [SECURITY](./SECURITY.md) · [Apache-2.0](./LICENSE)
