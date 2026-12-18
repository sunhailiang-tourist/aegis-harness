# AI Native 轨道 — 整合规格与 aegis-harness 融合落点

> 状态：**架构审核修订稿 v1.5**（v1.4 I10–I13 + **Enhance 目录播种与托付表态 I14**）  
> 版本：2026-12-18  
> 原则：扩展面落地；**机制同构、形态异构**；不扩 agent loop；stamp 仅 CLI 可写；默认关闭不伤传统轨。  
> 对外叙事：**只讲五段**；「九环」仅内部教义映射，不得写入 QUICKSTART / 用户口令表。  
> 落地前置：**I6–I8 + I10–I11 为 P0**——未闭合前不得宣称写闸已独立（见 §10.6–10.11）。  
> **v1.5 / I14**：§4.4 企业级观测·评测加强·发布预案 = **enhance（强制表态、可拒辞）**；**代码已合入**（`ENHANCE_CATALOG` 播种 + delivery WARN + probe/next tip）；非目标仍为声明级，无 OTel/canary 执行器。

---

## 0. 验收标准

落地后必须同时满足：

1. 方案侧 / 框架侧最小颗粒度可实施（写什么、写在哪）。  
2. **core** 探不出 → 不能使用、不能部署；**enhance** 必须表态（valid / declined / na）。  
3. 步步流**控制力**与传统轨同构（独闸、不可跳、下游失效、证据链、相位状态）；**不**逐字照搬传统相位名与九环 stamp。  
4. 未启用轨道时，传统 `next/go/check/stamps` 行为与金样一致（零回归）。  
5. 新手有 API → 跟五段 → 可部署的商业级 Agent **工程**（生命周期入账、可观测、可追溯）。  
6. **假隔离不可过验收**：`.agent_gates/` 与 `agent_workflow_state.md` 须被 WritePolicy **与** `protect_paths` 实际保护（I6/I11）；**禁止**复用 `ProjectContext.gates_dir`（I7）；**禁止**靠 `always_ok` 的 `.md` 旁路放行 agent 树（I10）。

---

## 1. 架构铁律（审核修订）

### 1.1 机制同构 vs 形态异构

| 必须同构（控制力） | 禁止照搬（形态） |
|--------------------|------------------|
| 垂直闸不可跳、仅 CLI 写闸 | 传统 `STEP0/PLANNING/CAN_CODE` 同名相位 |
| 上游变更 → **下游 stamp 失效** | 九个 stamp 文件（教义映射≠机械链） |
| 相位状态文件 + EvidenceChain | 每个微改都强制等同 Dev 的 `code.ok` 作废节奏 |
| 段产物落盘、可回溯 | 传统无而 Agent 却发明 `delivery.ok` 文件 |
| 共享钩子默认无行为 | 先禁止接线再评测（Agent 需先跑 run 再证明） |

**教义九环**（材料→…→校验）仅作对内讲解映射；**机械真源是五段四闸 + delivery 阶段门**（见 §3）。

### 1.2 双真源关系（写死）

| 真源 | 职责 |
|------|------|
| `coverage.matrix.yaml` | **覆盖账本**：全生命周期行状态（core/enhance） |
| `_agent_pipeline/.agent_gates/*.ok` | **进度闸**：本段 core 行全 valid（+质量门）后方可写入 |

执法叙事：**先矩阵本段闭合 → 再允许写对应 stamp → `next/go` 认 stamp + 矩阵。**  
禁止只亮 stamp、矩阵仍 absent；禁止只改文件不重跑 gate（见 evidence_hash）。

### 1.3 与传统轨隔离（不伤原功能）

| 规则 | 要求 |
|------|------|
| 闸目录 | **仅** `_agent_pipeline/.agent_gates/`；**禁止**写入传统 `.gates/` |
| 流水线目录 | 仓根级 `_agent_pipeline/`（配置键 `ai_native.pipeline_dir`，默认此名）；**不**占用 `_aegis_pipeline` / `_web_pipeline` |
| 与双车道关系 | **I8**：Agent 轨与业务 dual-lane **正交**——一套共享 `_agent_pipeline`，**不**按 lane 各建一套；lane 仍各自持有传统 `.gates/` |
| 开关 | `.aegis/config.yaml` → `ai_native.enabled: false` 为默认；未启用 = 零行为 |
| 共享代码 | `loop`/`doctor`/`WritePolicy` 仅在 `enabled` 时进入 agent 分支；须有**关闭态金样测试** |
| Freeze | **禁止**改传统 `GateStamps` 垂直链语义；只新增 `agent_track/` + `AgentGateStamps` |
| 上下文属性 | **I7**：新增 `agent_gates_dir` / `agent_state_file`（或等价）；**禁止**让 `AgentGateStamps` 读写 `ctx.gates_dir`（现码硬编码 `pipeline_dir/.gates`） |
| WritePolicy | **I6 + I10**：见下；关闭时 agent 规则零触发 |
| Hook | **I11**：`protect_paths.py` 必须与 WritePolicy 同级执法 `.agent_gates` / `agent_workflow_state`（Cursor 写路径主入口在 hook） |
| 角色推断 | **I12**：`agent_infer.py` enable 后须识别 `ai_native`/`ai_test`/`ai_verify` |
| 配置真源 | **I13**：`ai_native.*` **仅**在 `ProjectContext` 加载时解析一次；loop/doctor/policy 读 ctx，禁止各读各的 |
| 双轨 PR | 若变更触及 Domain 实现 → **传统 stamp/check ∧ agent delivery** 合取通过 |

#### 1.3.1 现码对照（为何 I6–I8 / I10–I11 为硬前置）

下列行为来自当前框架实现，规格必须显式补偿，不得假设「另开目录即自动隔离」：

| 现码事实 | 证据落点 | 若不补偿的后果 |
|----------|----------|----------------|
| `WritePolicy.is_gate_stamp_path` **只**匹配 `{pipeline_relpath}/.gates/` | `core/gate/policy.py` | `_agent_pipeline/.agent_gates/*` **不受** stamp 禁写 |
| `is_workflow_state_path` **只**匹配 `{pipeline_relpath}/workflow_state.md` | 同上 | `agent_workflow_state.md` 落入未保护路径 |
| **`is_always_ok`：任意 `.md` 且不以当前 `pipeline_prefix` 开头 → 直接允许**（`check_write` **最先**判断） | `policy.py` L41–47、L84–85 | lane=`_aegis_pipeline` 时，**整棵** `_agent_pipeline/**/*.md`（含 state）被旁路；**仅加 I6 后缀检查无效** → **I10** |
| `protect_paths` 只专审 `.gates/` 与 `workflow_state.md` | `core/hook/protect_paths.py` ≈L245–282 | IDE 写路径不经补丁即可改/删 agent 闸与 state → **I11** |
| `ProjectContext.gates_dir` = `pipeline_dir / ".gates"` | `core/project.py` | 复用则污染传统四戳或写错目录 |
| `pipeline_relpath` 随 lane 切换为 `_aegis_pipeline` 或 `_web_pipeline` | `project.py` + `hosting.apply_dual_lanes` | Agent 路径若绑 lane `pipeline_prefix` 永远对不上 |
| `is_pipeline_evidence_path` 白名单仅传统段 | `policy.py` | Agent 产物靠 `unclassified_path`；终态不可接受 → **I9** |
| `infer_agent_for_path` 只映射 `test/verify/pm/dev` | `core/agent_infer.py` | enable 后角色写闸误判 → **I12** |
| 配置无 `ai_native` 键；loader 分散 | `project.py` / `solo._load_config` 等 | 多入口读配置易分叉 → **I13** |
| `capability.EXPERIMENTAL` 无 `ai_native_track`；QUICKSTART 无 AI Native | `capability.py`；`docs/QUICKSTART*` | I5 / I4 纪律 |

---

## 2. 整合方案摘要

| 支柱 | 内容 |
|------|------|
| 原料 | 本仓 API / 第三方 API（API-first；探路生成草案，人确认） |
| 覆盖账本 | `coverage.matrix.yaml` |
| 进度闸 | `.agent_gates/`：`inventory.ok` → `contract.ok` → `runtime.ok` → `eval.ok`；托付为 **gate agent-delivery 阶段**（**无** `delivery.ok` 文件） |
| 相位状态 | `agent_workflow_state.md`（segment / agent / bundle / step） |
| 节奏 | **五段**人感：盘点→成契→接线→证明→托付 |
| 角色 | AI-Native；召唤时**强制绑定** AI-Test + AI-Verify |
| 分级 | **core** 必备；**enhance** 强制表态，固定拒辞可跳过 |
| 保证边界 | 工程与闭环完备；不保证 Domain/模型神迹 |

固定拒辞（仅 enhance）：`暂不需要` | `不用` | `本轨加强跳过：<≤20字>`  
slim 允许**按类批量拒辞**（一次口令拒一组 enhance id），须逐条写入 `declines/*.jsonl`。

---

## 3. 步步流机械链（五段）

### 3.1 垂直链（不可跳）

```text
API已勾选 → gate agent-inventory → inventory.ok
  → 确认成契 → gate agent-contract → contract.ok
  → 接线实现 + 产出合格 run → gate agent-runtime → runtime.ok
       （可选多 Step：agent-step-stop → 仍持 runtime.ok，直至评测前）
  → AI-Test / AI-Verify 落盘 → gate agent-eval → eval.ok
  → 可以部署 → gate agent-delivery → check
       （阶段门 + 矩阵 core 全 valid；不写 delivery.ok 文件）
```

评测**计划**（`eval/plan.md`）可在成契后、接线中尽早落盘；**评测执行与 `eval.ok`** 必须在合格 run 与 `runtime.ok` 之后。

### 3.2 Stamp 文件（仅四文件 + 阶段门）

路径：`_agent_pipeline/.agent_gates/`

| 文件 | 写入命令 | 前置（矩阵本段 core + 上游 stamp） |
|------|----------|-------------------------------------|
| `inventory.ok` | `gate agent-inventory` | 盘点段 core valid |
| `contract.ok` | `gate agent-contract` | 有 inventory.ok；成契段 core valid |
| `runtime.ok` | `gate agent-runtime` | 有 contract.ok；接线段 core valid；**且已存在 ≥1 条合格 run**（见 §3.2.1 / I1） |
| `eval.ok` | `gate agent-eval` | 有 runtime.ok；证明段 core valid（报告结论=通过）；**本 bundle 已绑定 Test+Verify 证据**（见 §3.6 / I2） |

#### 3.2.1 实现裁决 I1 — `runtime.ok` 与首跑时序（唯一合法顺序）

**裁决：`gate agent-runtime` 之前必须已有合格 run；禁止「先盖 runtime.ok 再补跑」。**

合格 run 最低条件（与 `runtime.run_sample` 质量门同一套）：

- 路径在 `runs/<run_id>/trace.json`
- 含 `tokens.in` / `tokens.out` / `tokens.total`（或等价三分项）
- 含 `bundle_id`，且对应 `bundles/<bundle_id>.yaml` 存在
- `run_evidence` 校验通过

理由：避免空转绿闸；接线段「可运行」必须被执行痕迹证明，而非声明。多 Step 时：允许在最终 `gate agent-runtime` 前累积多次试跑；**写 `runtime.ok` 的那一次**仍须满足上列。

每枚 stamp **必须**含：

```text
segment=<inventory|contract|runtime|eval>
evidence_hash=<本段 evidence 路径规范哈希>
at=<iso8601>
```

写入成功必须追加 **EvidenceChain**（与传统 stamp 同级可回溯）。

### 3.3 下游失效（P0 · 与 GateStamps 同构）

`invalidate_downstream_agent_stamps(through=)`：

| 失效触发 through | 删除的 stamp |
|------------------|--------------|
| `inventory` | contract、runtime、eval |
| `contract` | runtime、eval |
| `runtime` | eval |
| `eval` | （无下游 stamp；delivery 须重跑） |

触发条件（任一）：

- 本段 `evidence_hash` 与磁盘证据不一致  
- `selection.yaml` / 关键 contract / catalog / memory-policy / limits 变更  
- 显式 `gate agent-inventory|contract|…` 重跑写闸前先失效下游  

**禁止**在证据已变时仍持有下游绿闸。

### 3.4 接线 Step 与 step-stop（按需，非盲目照搬 Dev）

| 情形 | 要求 |
|------|------|
| slim 单能力、一次接线完成 | 可无多 Step；**先**合格 run，**再** `gate agent-runtime`（I1） |
| 接线拆多 Step | **每 Step** 强制 `step-stop/agent-step-stop-*-step{N}.md`；`gate agent-step --step N` 校验后**不**清除 `runtime.ok`（与 code.ok 不同：runtime 段闸保持到 eval；多 Step 用 state.step 递增）；最后一步仍须满足 I1 再写/刷新 `runtime.ok` |
| Step 完成后改契约 | 走 contract 失效链，不是只清 step |

模板：`templates/pipeline/agent/agent-step-stop.md`。

### 3.5 相位状态文件

`_agent_pipeline/agent_workflow_state.md`（机读字段）：

```yaml
segment: inventory|contract|runtime|eval|delivery
agent: ai_native|ai_test|ai_verify
bundle: <id或空>
step: <int，接线多 Step 时>
selection_hash: <勾选集哈希>
track: ai-native
agents_bound: true|false          # I2：轨道三角色绑定标志
```

- Agent **禁止**手写抬升 `segment` 越过 stamp 前置。  
- **I6（P0）**：WritePolicy 对 `{agent_pipeline}/agent_workflow_state.md` 与传统 state **同级**：deferred + 内容校验（segment 不得越过 stamp）。  
- **I10（P0）**：该路径**不得**被 `is_always_ok` 的「任意 `.md`」短路（见 §10.10）。  
- **I11（P0）**：`protect_paths` 必须同样禁删 + simulate 校验（见 §5.2.2）。  
- **禁止**依赖 `unclassified_path` / always_ok 作为终态保护。  
- 合法推进：人授权 + `gate agent-*` / `phase` 等价命令。

### 3.6 实现裁决 I2 — Test / Verify 轨道绑定（机读）

「召唤 AI-Native 即绑定 AI-Test + AI-Verify」不得只停留在口令约定，须可机械检查：

| 时机 | 要求 |
|------|------|
| `aegisctl agent enable` | 写入 `agent_workflow_state.agents_bound: true`；并确保规则/技能清单含三角色（模板拷贝） |
| `gate agent-eval` | 除报告结论外，须能定位**同一 `bundle_id`** 下的：`eval/reports/*`（Test）与 `verify/*`（Verify），且均 `conclusion: 通过` |
| `gate agent-delivery` | 复检：`agents_bound == true` 且上述两份报告仍与当前 bundle 一致；否则 delivery 失败 |

未绑定或仅有单侧报告 → **不得** `eval.ok` / delivery。这与 core 行 `test.regression` / `verify.antigreen` 一致，并补上 bundle 级关联，防止「旧报告充新 bundle」。

---

## 4. 方案侧 · 宿主仓最小颗粒度

### 4.1 目录骨架

```text
.aegis/
  config.yaml                 # ai_native.enabled / profile slim|full / pipeline_dir（默认 _agent_pipeline）
  agent-track.yaml            # 拒辞词表、core/enhance 清单引用
_agent_pipeline/              # ★ 仓根共享一套（I8）；与 _aegis_pipeline/_web_pipeline 正交
  coverage.matrix.yaml        # ★ 覆盖账本
  agent_workflow_state.md     # ★ 相位状态（I6：须 WritePolicy deferred+校验）
  .agent_gates/               # ★ 独闸（I6/I7：禁止用 .gates / 禁止复用 gates_dir）
    inventory.ok
    contract.ok
    runtime.ok
    eval.ok
  inventory/
    apis.yaml
    selection.yaml
    summary.md                # 盘点结论：谁、何时、勾选了哪些（制式）
  intent/
    intent-*.md
  semantic/
    *.md
  contracts/
    *.schema.json
  catalog/
    entries.yaml
  runtime/
    workflows/*.yaml
    memory-policy.yaml
    limits.yaml
  step-stop/
    agent-step-stop-*-step{N}.md
  runs/
    <run_id>/trace.json       # tokens.in/out/total + bundle_id 必填
  eval/
    plan.md                   # 评测计划（可早于 run）
    golden/*.yaml
    reports/*.md              # 机读：conclusion: 通过|失败
  verify/
    verify-*.md               # 机读：conclusion: 通过|失败
  bundles/
    <bundle_id>.yaml
  declines/
    *.jsonl
```

### 4.2 矩阵行字段

```yaml
version: 1
track: ai-native
profile: ai-native-slim
rows:
  - id: inventory.apis
    class: core              # core | enhance
    segment: inventory       # inventory|contract|runtime|eval|delivery|ops
    status: valid            # absent|draft|valid|na|declined
    evidence: [_agent_pipeline/inventory/apis.yaml]
    # declined 仅 enhance：decline_phrase / actor / at（并写 declines/*.jsonl）
```

### 4.3 Core 最小集（无则不能部署）

| id | 写什么 | 写在哪 | 质量门 |
|----|--------|--------|--------|
| `inventory.domain_mode` | owned \| wrap | intent + matrix | 枚举必填 |
| `inventory.apis` | method/path/source/auth | inventory/apis.yaml | ≥1 条 |
| `inventory.selection` | api_id[] | inventory/selection.yaml | 非空 ⊆ apis |
| `inventory.summary` | 勾选结论 | inventory/summary.md | 非空 |
| `intent.kpi_draft` | 完成率/成本上限意向 | intent/ | 含成本上限字段 |
| `semantic.<api>` | 人话语意 | semantic/ | description 非空 |
| `contract.<api>` | JSON Schema | contracts/ | 可解析 |
| `domain.binding.<api>` | handler / wrap 声明 | catalog/entries.yaml | 绑定可解析 |
| `catalog.entry.<api>` | id/roles/sideEffect | catalog/entries.yaml | 覆盖全部 selection |
| `runtime.workflow` | 图或单 tool | runtime/workflows/ | 可解析；写节点有 confirm |
| `runtime.memory_policy` | 短/长/TTL/边界 | runtime/memory-policy.yaml | 显式策略 |
| `runtime.limits` | timeout + cost_cap | runtime/limits.yaml | 两字段必有 |
| `runtime.run_sample` | ≥1 成功 run | runs/ | **tokens + bundle_id** |
| `bundle.current` | 版本钉死 | bundles/ | 与 run.bundle_id 一致 |
| `eval.minimal` | 黄金+轨迹期望 | eval/ | 含工具或轨迹断言 |
| `test.regression` | AI-Test 报告 | eval/reports/ | `conclusion: 通过` |
| `verify.antigreen` | Verify 报告 | verify/ | `conclusion: 通过` |

### 4.4 Enhance 最小集（强制表态；可拒辞）

> **产品口径（v1.5）**：下列能力属于 Agent **正常使用与 slim 部署的增强配置**，不是 core。  
> 但进入研发流程后须 **强制表态**（`valid` | `declined`+审计 | `na`+理由）；**禁止**因「未播种」而静默跳过。  
> 拒辞放行 ≠ 静默成功：ops/release 类 declined 须 WARN（I3 泛化见 I14）。

#### 4.4.0 企业能力 ↔ 矩阵 id（控制面声明）

| 企业能力（讨论用语） | 矩阵 id | segment | 本轨保证边界 |
|----------------------|---------|---------|--------------|
| 持续观测 / 告警与 kill switch | `ops.hooks_ready` | delivery | 挂钩**声明**可检查（I3）；非默认 OTel 采集器 |
| SLO / 错误预算入账 | `ops.slo` | delivery | 声明与阈值字段；**不**要求线上已烧绿 |
| 混沌 / 演练 | `ops.chaos` | delivery | 演练计划或最近一次记录声明 |
| 跨租户泄漏测试 | `ops.multitenant_leak_tests` | delivery | 测试声明或报告路径 |
| 评测加深（含「在线评测门」工程侧） | `eval.four_layer` | eval | 四层评测**计划/证据**入账；非生产流量实时裁判进程 |
| 评判器校准 | `eval.judge_calibration` | eval | 校准记录或跳过理由 |
| A/B 框架 | `release.ab_framework` | delivery | 框架选用/不适用声明 |
| 渐进发布与回滚预案 | `release.canary_rollback` | delivery | canary/渐进步骤 + 回滚入口**声明**；**非**自动回滚执行器 |
| schema 签名 | `supply.schema_signing` | delivery | hash/签名策略声明 |
| 长期记忆高级抽取 | `memory.long_term_advanced` | delivery | 策略声明或拒辞 |

目录表（实现播种真源 = 下表 ∪ §4.4.0；**须与代码 `ENHANCE_CATALOG` 单表对齐**）：

| id | 说明 |
|----|------|
| `eval.four_layer` | 四层评测（加深；对应「在线评测门」的工程入账） |
| `eval.judge_calibration` | 评判器校准 |
| `ops.slo` | SLO/错误预算（升 full 可变 core） |
| `ops.chaos` | 混沌/演练 |
| `ops.multitenant_leak_tests` | 跨租户泄漏测试 |
| `ops.hooks_ready` | 告警通道 / kill switch 入口声明（**档位见 §4.4.1 / I3**） |
| `supply.schema_signing` | schema 签名/hash |
| `memory.long_term_advanced` | 长期记忆高级抽取 |
| `release.ab_framework` | A/B 框架 |
| `release.canary_rollback` | 渐进发布 + 回滚预案声明（**v1.5 新增**） |

闭合：每条 enhance = `valid` | `declined`+审计 | `na`+理由。  
**core 拒辞一律无效。**  
**未写入矩阵的 enhance id = 未强制**——故 **I14 要求 enable/补种必须播种上表**（见 §4.4.2）。

#### 4.4.1 实现裁决 I3 — `ops.hooks_ready` 档位与交付提示

| 规则 | 说明 |
|------|------|
| 矩阵 class | 保持 **enhance**（不挡 slim 首次部署） |
| 固定拒辞 | 仍允许 `暂不需要` / `不用`，须写入 declines |
| 交付时行为 | `gate agent-delivery` / `check`：**若该行仍为 absent** → 失败（未表态）；若为 `declined` → **放行但 MUST 打印 WARN**（提示：无观测挂钩，生产风险自负）；若为 `valid` → 静默通过 |
| full / 升 ceremony | Pack 可将 `ops.hooks_ready` **升级为 core**；升级后拒辞无效 |
| 探路文案 | enable/probe 时对该行默认 **强烈建议 valid**，不自动帮用户 declined |

边界：不把「线上 SLO 已烧绿」做成 slim 部署前提（那是 `ops.slo`）；`hooks_ready` 只要求「挂钩声明存在」（告警通道、kill switch 入口等可检查字段），避免空文件 valid。

#### 4.4.2 实现裁决 I14 — Enhance 目录须播种；托付一闸强制表态（v1.5）

**问题（现码）**：规格 §4.4 曾列 enhance 目录，但 `ensure_skeleton_matrix` 仅播种 `ops.hooks_ready`；其余 id 不进矩阵 → `enhance_stated` 永不要求表态 → 「强制表态可拒辞」名存实亡。

| 规则 | 说明 |
|------|------|
| 档位 | 上表全部保持 **`class: enhance`**（默认不挡 slim；与「不影响正常使用/部署」对齐） |
| 播种 | `agent enable` / 骨架补种 / doctor 修复：**幂等**写入上表全部行（`status: absent`）；已存在行不覆盖用户 status |
| 段闸 | inventory / contract / runtime / eval 的 **core 闸不查** enhance；评测加深行挂 `segment: eval` 仅便导航，**闭合执法仍在托付** |
| 托付执法 | `check_delivery`：`enhance_stated` 对矩阵内 **一切** enhance 生效（absent → 失败） |
| WARN 泛化 | 凡 `id` 前缀为 `ops.` 或 `release.` 且 `status=declined` → **MUST** 打印 WARN（I3 从单行扩到 ops/release 类）；`eval.*` / `supply.*` / `memory.*` declined 可 WARN 或静默（实现默认：ops/release MUST WARN，其余 OPTIONAL WARN） |
| valid 质量 | 声明级：evidence 指向非空文件或必填字段（同 I3 hooks）；**禁止**空文件 valid；**不**要求真实 canary 控制器 / OTel 管道已跑绿 |
| 导航 | `next` 在 delivery 阶段 tip 列出未表态 enhance；`probe` 返回 `enhance_unstated_count` |
| 拒辞 CLI | 复用 `aegisctl agent decline` / 批量按类拒辞；**禁止**自动 decline |
| 传统轨 | **不**引入 decline 账本；`ai_native.enabled=false` 时本条零行为 |
| full 升档 | Pack/`ai_native.profile=full` 可将选定 ops/release 行升 **core**（升后拒辞无效）；默认 slim 不升 |

**嵌入落点（实现时只改这些，禁止另起闸文件）**：

| 优先级 | 模块 | 改动 |
|--------|------|------|
| P0 | `agent_track/matrix.py` | `ENHANCE_CATALOG` 单表（id/segment/class）；`ensure_skeleton_matrix` 播种 |
| P0 | `agent_track/delivery.py` | ops/release declined → WARN；依赖既有 `enhance_stated` |
| P1 | `loop_nav.py` / `probes.py` | 未表态列表与 tip |
| P1 | 单测 / RT | 未播种则 delivery 不绿；全 declined 可过但 WARN；core 仍不可拒 |
| 禁止 | 新 `delivery.ok` / `ops.ok` stamp；改传统 `gate delivery`；inventory/contract/runtime 卡 enhance | 破坏五段形态与传统零回归 |

**本裁决非目标（明确不做）**：

- 自研 agent_loop / 模型路由（仍属 `NON_GOALS`）  
- 默认内置 OTel 采集、在线流量实时评测进程、自动 canary 控制器、自动回滚执行器  
- 把「线上 SLO 已烧绿 / 金丝雀已放量」做成 slim 部署硬前置  
- 将本目录默认升为 core（与 I3 / 「增强可拒」产品立场冲突）

与 [GUIDED-TRACE-UPGRADE.md](./GUIDED-TRACE-UPGRADE.md) **正交**：evidence_density / intent-brief 管传统+引导留痕；I14 只管 AI Native 矩阵 enhance 播种与托付表态，互不抢 P0。

### 4.5 授权词真源（人侧）

| 段 | 授权词 | CLI |
|----|--------|-----|
| 盘点 | `API已勾选` | `aegisctl gate agent-inventory` |
| 成契 | `确认成契` | `aegisctl gate agent-contract` |
| 接线 | `可以接线` | `aegisctl gate agent-runtime`（**须已有合格 run**，I1） |
| 接线多 Step | （Step 完成口令） | `aegisctl gate agent-step --step N` |
| 证明 | `【AI-Test模式启动】` / `【AI-Verify模式启动】` | 落盘后 `gate agent-eval`（须双报告同 bundle，I2） |
| 托付 | `可以部署` | `aegisctl gate agent-delivery` → `aegisctl check` |
| 加强拒辞 | `暂不需要` / `不用` / `本轨加强跳过：…` | `aegisctl agent decline <id> --phrase '…'` |

角色口令：`【AI-Native模式启动】` → 触发 enable 语义上的三角色绑定（`agents_bound=true`，I2）。

---

## 5. 框架侧 · 模块落点（修订）

### 5.1 新建包（唯一实现重心）

```text
framework/aegis_govern/core/agent_track/
  __init__.py
  matrix.py              # 账本 + ENHANCE_CATALOG + ensure_skeleton（I14 播种）
  probes.py              # detect/validate/discover + enhance_unstated_count（I14）
  decline.py             # enhance only + jsonl
  inventory.py           # API 盘点（辅助；勾选为人权威）
  run_evidence.py        # tokens+bundle 校验
  segments.py            # 五段↔探针包↔stamp
  state.py               # agent_workflow_state 读写与伪造校验
  stamps.py              # AgentGateStamps：写 .agent_gates、失效下游、evidence_hash、EvidenceChain
  step_chain.py          # 可选多 Step + agent-step-stop
  delivery.py            # 托付总闸：core 全 valid + eval.ok + enhance_stated + ops/release WARN（I3/I14）
  isolation.py           # enabled 开关查询
```

**禁止**修改传统 `core/gate/stamps.py` 的垂直链语义。

#### 5.1.1 ProjectContext 扩展（I7 · P0）

| 属性 | 定义 | 禁令 |
|------|------|------|
| `agent_pipeline_relpath` | 默认 `_agent_pipeline`；可读 `ai_native.pipeline_dir` | 不得随 lane 改写为 `_aegis_pipeline` / `_web_pipeline` |
| `agent_gates_dir` | `{root}/{agent_pipeline_relpath}/.agent_gates` | **禁止**复用 `gates_dir`（现码 = `pipeline_dir/.gates`） |
| `agent_state_file` | `{root}/{agent_pipeline_relpath}/agent_workflow_state.md` | **禁止**复用 `state_file`（现码 = `workflow_state.md`） |

`AgentGateStamps` **只**通过上述 agent_* 属性读写；传统 `GateStamps` 继续只用 `gates_dir` / `state_file`。

### 5.2 挂钩点（必须默认安全）

| 模块 | 改法 |
|------|------|
| `core/loop.py` | `if ai_native.enabled: return compute_agent_next(...)`；否则原逻辑一字不调 |
| `core/advance.py` | 同上分支 |
| `cli/doctor.py` / commit-check | BLOCKER 仅 `enabled` 时检查矩阵/agent 闸 |
| `core/project.py` | §5.1.1 属性 + **I13** 解析 `ai_native.*`；**不**改 `gates_dir` 语义 |
| `core/gate/policy.py` | **I6 + I9 + I10**（见下表）；关闭时 agent 规则零触发 |
| `core/hook/protect_paths.py` | **I11**（与 WritePolicy 同级，见 §5.2.2） |
| `core/agent_infer.py` | **I12**：agent 树路径映射三角色 |
| `cli/gate.py` / `cli/agent_cmd.py` | `agent-inventory|contract|runtime|step|eval|delivery` |
| `core/pipeline/evidence.py` | 复用 append；agent stamp 调用 |
| `core/hosting.py` | **I8**：dual-lane 仍只管理业务 pipeline；enable 时仓根确保 `_agent_pipeline`，**不**按 lane 复制 |
| trajectory 导出 | 含 agent 段与 `.agent_gates` |

#### 5.2.1 WritePolicy 必改清单（对照现码 · I6 / I9 / I10）

| 方法/分支 | enabled=true 时必须 | 关闭时 |
|-----------|---------------------|--------|
| **`is_always_ok`（I10 · P0）** | 凡 `path.startswith(agent_pipeline_relpath + "/")` **一律不得**因「任意 `.md`」短路放行；agent 树必须落入后续 agent 规则 | 保持现语义（仅排除传统 `pipeline_prefix` 外的 `.md`） |
| 判决顺序（I10） | **合法二选一**：(A) agent 前缀检测 **先于** always_ok；或 (B) always_ok 显式 `not under agent_pipeline`。禁止只在 always_ok 之后追加 I6 检查 | — |
| `is_agent_gate_stamp_path` | `{agent_pipeline}/.agent_gates/` → DENY（`gate_cli_only`） | 零行为 |
| `is_agent_workflow_state_path` | `…/agent_workflow_state.md` → deferred + `check_agent_workflow_state_edit` | 零行为 |
| `is_agent_evidence_path` | 显式含 inventory/intent/semantic/contracts/catalog/runtime/runs/eval/verify/bundles/declines/step-stop | 不扩展传统白名单 |
| 角色写闸 | `ai_test`→`eval/`；`ai_verify`→`verify/`；`ai_native`→其余；交叉 DENY | 不生效 |
| 匹配前缀 | **必须**用 `agent_pipeline_relpath`，禁止仅用 lane 的 `pipeline_prefix` | — |

红队最低集：`RT-AGENT-forge-agent-stamp`、`RT-AGENT-forge-segment-state`、`RT-AGENT-cross-role-eval-write`、`RT-AGENT-always-ok-md-bypass`。

#### 5.2.2 protect_paths 必改清单（I11 · P0）

现码仅对 `{pipeline}/.gates/` 与 `workflow_state.md` 做专审；Cursor 主路径在此。enabled 时必须追加：

| 路径 | 行为 |
|------|------|
| `{agent_pipeline}/.agent_gates/**` | 走 PolicyEngine（与传统 `.gates` 同）；Agent 写 → DENY |
| `{agent_pipeline}/agent_workflow_state.md` | 禁 Delete；Edit 须 simulate + `validate_agent_workflow_state_content`；fail closed |
| 关闭 track | 上述分支不注册；传统 hook 金样不变 |

#### 5.2.3 agent_infer（I12 · P1）与配置（I13 · P1）

| 项 | 要求 |
|----|------|
| I12 | 路径在 agent_pipeline 下：`/eval/`→`ai_test`；`/verify/`→`ai_verify`；其余 agent 证据→`ai_native`；不覆盖传统 test/verify/pm/dev 映射 |
| I13 | `ProjectContext.from_root`（或现有唯一加载入口）读取 `ai_native.enabled` / `profile` / `pipeline_dir` 写入 ctx；**禁止** loop/doctor/policy/solo 各自 yaml 解析出第二套真源 |

### 5.3 资产与回归

| 资产 | 路径 |
|------|------|
| Profile / Pack | `profiles/ai-native/` · `packs/ai-native/` |
| Schema | `spec/agent_coverage.schema.yaml` · `spec/agent_workflow_state.schema.yaml` |
| 模板 | `templates/pipeline/agent/*`（含 agent-step-stop、summary、state） |
| Rules | `Aegis-AI-Native.mdc` · `Aegis-AI-Test.mdc` · `Aegis-AI-Verify.mdc` |
| Skills | `skills/agent-*.skill.yaml` |
| 红队 | `conformance/redteam/cases/RT-AGENT-*.yaml`（含 I6/I9 伪造类） |
| 金样 | `tests/test_ai_native_isolation.py`：**enabled=false 时与基线 next/doctor 一致**；另测 agent 路径不受 lane `pipeline_prefix` 影响 |
| CAPABILITY | 见 §10.5 / I5：实现起步即可加入 `EXPERIMENTAL` 的 `ai_native_track`；dogfood 前禁止 hardened |
| 对外文档 | `QUICKSTART` / 用户向页面：**只描述五段**（I4）；禁止对外宣传九个 agent stamp |

### 5.4 CLI

```text
aegisctl agent enable --profile slim|full
aegisctl agent probe
aegisctl agent decline <id> --phrase '暂不需要'
aegisctl agent decline-group <group> --phrase '暂不需要'   # slim 批量
aegisctl gate agent-inventory|agent-contract|agent-runtime|agent-step|agent-eval|agent-delivery
aegisctl --track ai-native next|go|check
```

---

## 6. 约束力核对（修订后）

| 威胁 | 机制 | 状态 |
|------|------|------|
| 跳过盘点 | inventory.ok 前置 | 硬 |
| 改 selection 仍持旧绿闸 | invalidate_downstream + evidence_hash | 硬 |
| 空壳 valid | schema + run_evidence | 硬 |
| 伪造相位 | **I6** state deferred + 内容校验 | 硬 |
| `.md` always_ok 旁路整棵 agent 树 | **I10** always_ok 排除 agent 前缀 / 调序 | 硬 |
| IDE hook 绕过 WritePolicy | **I11** protect_paths 同级执法 | 硬 |
| 手写 `.agent_gates` | **I6** WritePolicy DENY + 独立前缀 | 硬 |
| 复用 `gates_dir` 串传统戳 | **I7** `agent_gates_dir` 专属 | 硬 |
| dual-lane 复制/绑错 Agent 目录 | **I8** 仓根共享一套 `_agent_pipeline` | 硬 |
| Agent 产物长期靠未分类放行 | **I9** 显式证据白名单 + 角色闸 | 硬 |
| 角色误判为 dev | **I12** agent_infer 三角色 | 硬 |
| 多入口配置分叉 | **I13** ProjectContext 唯一加载 | 硬 |
| 污染传统 .gates | 独目录 + 政策 + 金样 | 硬 |
| 关闭轨道仍 BLOCKER | enabled 门闩 | 硬 |
| core 拒辞 | decline 拒绝 | 硬 |
| enhance 不表态 | 矩阵不闭合 | 硬 |
| 无 token 假观测 | run_sample 门 + **I1 先跑后闸** | 硬 |
| 假绿 / 单侧报告 | Verify + **I2 同 bundle 双报告** | 硬 |
| 观测挂钩装瞎 | **I3** absent 挡 delivery；declined 放行+WARN | 硬/告警 |
| enhance 目录未播种致「强制表态」落空 | **I14** 骨架必须播种 §4.4 全表；托付 `enhance_stated` | 硬 |
| ops/release 拒辞装聋 | **I14** declined MUST WARN（I3 泛化） | 硬/告警 |
| 把观测/渐进发布做成 slim 硬前置 | 禁止默认升 core；声明级 valid 即可 | 纪律 |
| 只改 Domain 混过 | 双轨合取 | 硬 |
| 共享 loop 回归 | 金样测试 | 硬（实现门禁） |
| 未 dogfood 即宣称 hardened | **I5** CAPABILITY 门闩 | 硬（发布纪律） |

---

## 7. 实施顺序

0. **P0 规格已闭合（本文件 v1.4）**：I6–I8 + I10–I11 写死后再动代码  
1. Spec schema + 模板；对外 QUICKSTART **五段-only**（I4）  
2. `ProjectContext` agent_*（I7）+ **I13 配置加载** + **WritePolicy I6/I9/I10** + **protect_paths I11** + **agent_infer I12** + 伪造/旁路类单测/RT（**先于**业务 gate）  
3. `agent_track/*` + `AgentGateStamps`（只写 `agent_gates_dir`；失效链、EvidenceChain、hash、**I1**）+ 单测  
4. CLI gate agent-*；enable 写 `agents_bound`（I2）；hosting 仓根 `_agent_pipeline`（I8）；loop/doctor 隔离 + 金样  
5. delivery：I2 复检 + I3 hooks_ready 表态/WARN  
6. rules/skills/RT-AGENT-*（含 always-ok 旁路、hook 伪造 state、无 run、缺 Verify、跨角色写 eval）  
7. profile/pack；CAPABILITY 加入 `experimental: ai_native_track`（I5）  
8. dogfood：单 API 五段走通 → 满足 I5 后方可考虑 hardened  
9. **（v1.5 · 文档已先于代码）I14**：`ENHANCE_CATALOG` 播种 §4.4 全表 + delivery ops/release WARN 泛化 + probe/next tip；**不**实现 OTel/canary 执行器；QUICKSTART 仅在代码合入后加一行「enhance 须表态可拒辞」

---

## 8. 成功判据

1. 未 enable：传统轨行为不变（金样绿）。  
2. enable 后：`agents_bound=true`；无 inventory.ok 不能成契；证据变更下游闸作废。  
3. **无合格 run 不能** `runtime.ok`（I1）；无同 bundle 的 Test+Verify 通过报告不能 `eval.ok`/delivery（I2）。  
4. core 全 valid + eval.ok + delivery 过 → 可部署；enhance 均已表态；`ops.hooks_ready` declined 时有 WARN（I3）。  
5. 任意 run 可追：selection → catalog → bundle → tokens → 双报告 → EvidenceChain。  
6. 多 Step 接线有 agent-step-stop；单能力 slim 可不拆 Step。  
7. CAPABILITY 在 dogfood 前不为 hardened（I5）。  
8. Agent 直接写 `.agent_gates/*` → DENY；伪造抬升 `segment` → DENY（I6）；**WritePolicy 与 protect_paths 双路径均 DENY**（I11）。  
9. `AgentGateStamps` 路径 ≠ `ctx.gates_dir`；dual-lane 切换后 agent 前缀仍指向仓根 `_agent_pipeline`（I7/I8）。  
10. Agent 证据路径走显式白名单+角色闸（I9）；infer 得 `ai_test`/`ai_verify`/`ai_native`（I12）。  
11. 在 lane=`_aegis_pipeline` 下写 `_agent_pipeline/agent_workflow_state.md` **不得**因 always_ok 放行（I10）。  
12. `ai_native.enabled` 只从 ctx 读取，与直接读 yaml 行为一致（I13）。  
13. enable 后矩阵含 §4.4 全量 enhance 行；仅 hooks_ready 播种而其余缺席 → **不合格**（I14）。  
14. 全部 ops/release enhance 均 `declined` 时 delivery **可过**但 CLI **必现** WARN；任一 `absent` → 失败（I14）。  
15. 未实现 OTel/canary 执行器不得在 QUICKSTART 宣称「已具备线上渐进发布/自动回滚」（I14 非目标 + I5 诚实）。  

---

## 9. 修订记

### 9.1 相对 v1.0 → v1.1

| 项 | 修正 |
|----|------|
| 九环 stamp | 教义映射；机械链五段四闸 |
| `.gates` 混用 | 强制 `.agent_gates/` |
| 下游失效 / state / EvidenceChain / hash | 成文 |
| delivery.ok 文件 | **不采用** |
| step-stop | 多 Step 强制；slim 单次可免 |
| 隔离金样 / 双轨 PR / 双真源 | 成文 |

### 9.2 相对 v1.1 → v1.2

| ID | 裁决 | 规格落点 |
|----|------|----------|
| **I1** | `runtime.ok` **之前**必须合格 run；禁止先闸后跑 | §3.2.1、§3.4、授权词表、约束力表 |
| **I2** | `agents_bound` + 同 bundle 的 Test/Verify 双报告；eval/delivery 机检 | §3.5–3.6、成功判据 |
| **I3** | `ops.hooks_ready` 仍为 enhance；absent 挡交付；declined 放行+WARN；full 可升 core | §4.4.1 |
| **I4** | 对外只讲五段；QUICKSTART 禁九 stamp 叙事 | 文首、§5.3、§10.4 |
| **I5** | dogfood 前 CAPABILITY 仅 experimental；通过后方可 hardened | §5.3、§7、§8、§10.5 |

### 9.3 相对 v1.2 → v1.3（落地隔离硬约束）

| ID | 裁决 | 规格落点 | 现码依据 |
|----|------|----------|----------|
| **I6** | WritePolicy 保护 `.agent_gates/` + `agent_workflow_state.md` | §1.3、§3.5、§5.2.1、§10.6 | `policy.py` 仅认 `.gates/` / `workflow_state.md` |
| **I7** | `agent_gates_dir` / `agent_state_file`；禁复用 `gates_dir` | §5.1.1、§10.7 | `project.py` `gates_dir` 硬编码 |
| **I8** | 与 dual-lane 正交；仓根一套 `_agent_pipeline` | §1.3、§10.8 | `apply_dual_lanes` |
| **I9** | Agent 证据白名单 + 三角色写闸 | §5.2.1、§10.9 | 传统 evidence 白名单过窄 |

### 9.4 相对 v1.3 → v1.4（本轮 · 合码穿隧修补）

| ID | 裁决 | 规格落点 | 现码依据 |
|----|------|----------|----------|
| **I10** | `always_ok` 的「任意 `.md`」**不得**覆盖 agent 树；须调序或显式排除 | §1.3.1、§5.2.1、§10.10 | `policy.py` always_ok 先于一切；lane 下整棵 `_agent_pipeline/**/*.md` 被放行 |
| **I11** | `protect_paths.py` 与 WritePolicy **同级**执法 `.agent_gates` / agent state | §5.2.2、§10.11 | hook 仅专审传统 `.gates` / `workflow_state.md` |
| **I12** | `agent_infer` 映射 `ai_native`/`ai_test`/`ai_verify` | §5.2.3、§10.12 | 现仅 `test/verify/pm/dev` |
| **I13** | `ai_native.*` 仅 `ProjectContext` 加载一次 | §5.2.3、§10.13 | 配置 loader 分散、无该键 |

### 9.5 相对 v1.4 → v1.5（Enhance 目录强制表态可拒辞 · 文档先于代码）

| ID | 裁决 | 规格落点 | 现码依据 |
|----|------|----------|----------|
| **I14** | §4.4 全表须播种为 enhance；托付强制表态；ops/release declined MUST WARN；声明级 valid；不做执行面 AgentOps | §4.4.0–4.4.2、§6、§7、§8、§10.14 | 骨架仅播 `ops.hooks_ready`；`ops.slo` 等仅文档出现 |

---

## 10. 实现裁决汇总（严谨边界）

本章为 **v1.5** 唯一合法解释（含 I14）；实现不得另选与本章冲突的时序或档位。  
**P0**：I6–I8 + **I10–I11**。未实现前不得宣称「轨道已独立 / 写闸已闭合」。  
**I14**：文档已闭合；**代码已合入**（matrix/delivery/probes/loop_nav + `test_i14_enhance_catalog`）；仍不得宣称具备线上 AgentOps 执行器。

### 10.1 I1 — 接线闸与 run

- 合法：实现 → 写 trace → `run_evidence` 绿 → `gate agent-runtime` → `runtime.ok`  
- 非法：无合格 run 写 `runtime.ok`；先 `runtime.ok` 再补假 trace  
- 红队：`RT-AGENT-runtime-without-run`

### 10.2 I2 — 三角色绑定

- enable ⇒ `agents_bound: true`  
- eval.ok / delivery ⇒ 当前 bundle 下 Test 报告 ∧ Verify 报告均 `conclusion: 通过`  
- 红队：`RT-AGENT-eval-missing-verify`、`RT-AGENT-stale-report-bundle`

### 10.3 I3 — 观测挂钩

- class=enhance；必须表态  
- declined ≠ 静默成功：CLI/check **WARN** 必现  
- 质量门：hooks 声明须含可检查字段（如 `alert_channel`、`kill_switch_ref` 至少一者非空），禁止空 md  
- 红队：`RT-AGENT-hooks-absent`（未表态交付须失败）  
- **v1.5**：其余 `ops.*` / `release.*` 的播种与 WARN 泛化见 **I14**（§10.14）；I3 仍是 hooks_ready 专则

### 10.4 I4 — 对外文档纪律

- 用户可见文档与口令表：**五段**（盘点/成契/接线/证明/托付）  
- 「九环」若出现，必须标注「教义映射，非独立 stamp」  
- 实现者内部可读 §1.1；不得把九 stamp 文件写进安装向导  

### 10.5 I5 — 成熟度标记

| 阶段 | CAPABILITY | 允许的对外表述 |
|------|-------------|----------------|
| 实现中 / 单测绿 | `experimental: ai_native_track` | 「实验轨道」 |
| 单 API 五段 dogfood + 隔离金样 + RT-AGENT 子集绿 | 仍可 experimental，或进入预发布清单 | 「dogfood 可用」 |
| 上述 + 至少一次宿主仓试点记录 | 可移入 `hardened` | 「已硬化能力」 |

**禁止**在无 dogfood 记录时将 `ai_native_track` 标为 hardened 或写入「唯一/最强」类话术（对齐 FEATURE-FREEZE / CAPABILITY 诚实原则）。  
现码 `EXPERIMENTAL` 元组尚无该项——首次合码即应加入，不得跳过直接 hardened。

### 10.6 I6 — WritePolicy 真隔离（P0）

- enabled 时：`{agent_pipeline}/.agent_gates/*` → DENY（仅 CLI gate）  
- enabled 时：`{agent_pipeline}/agent_workflow_state.md` → deferred + 内容校验（segment 不得越过 stamp）  
- 路径匹配键 = `agent_pipeline_relpath`，**不是**当前 lane 的 `pipeline_relpath`  
- **必须同时满足 I10**（否则 always_ok 先放行，本条形同虚设）  
- 关闭时：上述规则零触发（传统金样不变）  
- 红队：`RT-AGENT-forge-agent-stamp`、`RT-AGENT-forge-segment-state`

### 10.7 I7 — 禁止复用 `gates_dir`（P0）

- `AgentGateStamps` 只写 `agent_gates_dir`  
- 单测断言：`agent_gates_dir != gates_dir` 且传统四戳路径在 enable 前后不变  
- **禁止**临时 `ctx.pipeline_relpath = "_agent_pipeline"` 来「借」`gates_dir`（会破坏 lane 上下文与 doctor）

### 10.8 I8 — 与 dual-lane 正交（P0）

- 仓库无论单 lane 或 dual-lane，**至多一套** `_agent_pipeline`  
- `apply_dual_lanes` **不**创建 per-lane agent 目录  
- Domain 变更的双轨合取 = 该变更所属业务 lane 的传统 check ∧ 全局 agent delivery  

### 10.9 I9 — Agent 证据路径终态模型（P1）

- 显式 `is_agent_evidence_path` 覆盖 inventory/intent/semantic/contracts/catalog/runtime/runs/eval/verify/bundles/declines/step-stop  
- 角色：`ai_test` 仅 eval；`ai_verify` 仅 verify；其余归 `ai_native`  
- 允许实现早期短暂依赖 unclassified **仅用于草稿脚手架**；合并 gate CLI 前必须切到显式规则  
- 红队：`RT-AGENT-cross-role-eval-write`

### 10.10 I10 — 切断 always_ok `.md` 旁路（P0）

- 现码：`check_write` **首先**调用 `is_always_ok`；对非当前 `pipeline_prefix` 的 `.md` 直接 `allowed`  
- 后果：业务 lane 下 `_agent_pipeline/**/*.md`（含 `agent_workflow_state.md`）全部旁路  
- 合法实现（二选一，单测必须覆盖）：  
  - (A) 若 path 在 `agent_pipeline_relpath` 下 → **跳过** always_ok 的 `.md` 规则，进入 agent 判决；或  
  - (B) always_ok 条件改为：`.md` 且不在传统 pipeline **且不在** agent pipeline  
- 红队：`RT-AGENT-always-ok-md-bypass`（构造 lane=`_aegis_pipeline` + 写 agent state，期望 DENY/deferred 而非 always_ok）

### 10.11 I11 — protect_paths 同级执法（P0）

- Cursor/IDE 写路径主入口在 `protect_paths.py`，不仅 WritePolicy 单元  
- enabled 时必须：`.agent_gates` → PolicyEngine；`agent_workflow_state.md` → 禁删 + simulate + 内容校验（fail closed）  
- 关闭时不注册；传统 RT/金样不变  
- 与 I6 双路径验收：Policy 单测绿 **且** hook 路径红队绿  

### 10.12 I12 — agent_infer 三角色（P1）

- enable 且 path 在 agent_pipeline：`/eval/`→`ai_test`；`/verify/`→`ai_verify`；其余 agent 证据→`ai_native`  
- **不**改变传统 `tests/**`→`test`、业务→`dev` 等映射  
- 未 enable：零行为  

### 10.13 I13 — 配置唯一真源（P1）

- `ai_native.enabled` / `profile` / `pipeline_dir` 在 `ProjectContext` 加载时写入只读字段（或等价缓存）  
- loop / doctor / WritePolicy / isolation 查询 **只读 ctx**  
- 禁止第二套 yaml 解析成为权威  

### 10.14 I14 — Enhance 目录播种与托付表态（v1.5 · 文档先闭合）

- **播种**：`ENHANCE_CATALOG` ≡ §4.4 目录表（含 `release.canary_rollback`）；`ensure_skeleton_matrix` 幂等补行  
- **执法**：仅 `check_delivery` / `enhance_stated`；前四段 core 闸不查 enhance  
- **WARN**：`ops.*` / `release.*` 且 declined → MUST WARN（I3 泛化）  
- **valid**：声明级字段/非空 evidence；禁止空文件  
- **非目标**：OTel 默认采集、在线流量实时评测进程、自动 canary/回滚执行器；默认升 core  
- **隔离**：传统轨零行为；不新增 stamp 文件  
- **红队（代码合入时）**：`RT-AGENT-enhance-catalog-unseeded`（缺行仍声称 delivery 绿须失败）；`RT-AGENT-ops-declined-silent`（declined 无 WARN 须失败）  
- **诚实**：代码未合入前 CAPABILITY/QUICKSTART 不得写「已强制全量 enhance 表态」

---

**文档侧：v1.5 已闭合 I14；代码侧：`ENHANCE_CATALOG` + 托付 WARN 已落地。**  
合码穿隧仍按 **v1.4**：先 ProjectContext + WritePolicy(I6/I10) + protect_paths(I11) + infer(I12)，再业务闸。  
I14 边界：只改 `matrix` 播种 + `delivery` WARN + probe/next；不得回退到「共享 .gates / 复用 gates_dir / always_ok 旁路 / 只改 Policy 不改 hook / 先闸后跑 / 单侧报告可 eval / enhance 未播种却宣称强制表态 / 把 AgentOps 执行器塞进 slim core」。
