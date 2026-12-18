# 引导式可回溯研发流 — 最佳升级策略

> 状态：**v1.2 · P0 已落地**（2026-12-18 · U1–U5 进代码；P1/P2 未做）  
> 目标：人 + AI 可上手；产出与引导**可靠**；研发流**可回溯**；全栈与 Agent **同构可引导**；保持档位灵活；**多业务线不耦合**。  
> 约束对齐：[FEATURE-FREEZE.md](./FEATURE-FREEZE.md)（**不拆改** `materials→plan→test→code`）· [GATES.md](./GATES.md) · [CEREMONY-GUIDE.md](./CEREMONY-GUIDE.md) · [AI-NATIVE-TRACK.md](./AI-NATIVE-TRACK.md)  
> 非目标：自研编排器；六类长文 KPI；默认 solo=full；新增 `aegisctl density` CLI（P0 不做）。  
> **正交**：[AI-NATIVE-TRACK.md](./AI-NATIVE-TRACK.md) **v1.5 / I14**（Enhance 目录播种与托付表态）不抢本文件 P0/P1；evidence_density ≠ agent enhance 账本。

**实现状态**：P0（U1–U5）已进代码——`resolve_evidence_density` · `PlanSpec.check_intent_brief` · `ai_native.code_prefix` · doctor/next tip · `intent-brief-template.md`。P1/P2（U6–U13）与 `merge_step_packet` 仍未做。

---

## 0. 一句话策略

**绝对约束仍是闸链与 stamp；升级的是「证据密度 + 短制式 + next 唯一引导 + 双轨同构落点」。**  
灵活靠 **ceremony 推导 density（可显式覆盖）+ 类型 + 拒辞/na 留痕**，不靠静默跳过。

---

## 1. 验收标准（升级后必须同时成立）

1. **新手**：只跟 `solo · next · go · check`（Agent 另加 `agent enable` + `--track ai-native`）。  
2. **可回溯**：放行点可追到档位要求的证据子集，文件可点开。  
3. **可靠**：关键产出由 CLI/Hook 机械检查；Rules 不执法。  
4. **灵活**：hotfix→density=slim；standard→guided；regulated→full；可显式覆盖 density。  
5. **全栈**：lane 正交；**禁止**按 lane 复制 `_agent_pipeline` 或 `src/agents` 根。  
6. **Agent**：证据只在 `_agent_pipeline`；实现只在**单一** `ai_native.code_prefix`（默认 `src/agents/`，见 §6.1）。  
7. **Freeze**：不新增第五垂直业务 stamp；intent 检查挂在 `gate plan`。

---

## 2. 现状洞与增强点（对照实据）

| 层 | 实据现状 | 升级动作 |
|----|----------|----------|
| 需求资料 | `validate_materials_for_plan`：新功能禁 na；hotfix `allow_materials_na=True` | **保持**；由 ceremony 管，不另造阀 |
| 需求计划 | `PlanSpec` 无 intent 检查；有 `STEP0.md`/`pm-*.md` 无专闸 | **P0：`intent-brief` 短制式，挂 `gate plan`** |
| 开发计划 | `gate plan`→PlanSpec v2 已硬 | **P1：引用 brief/materials** |
| Step/测/验 | `gate start` 仅 `step>1` 查联动链；`delivery` 只查 final-regression+change-summary | **P1：引导前移**；slim **不**假装 delivery 已要求 stop（见 §4） |
| Agent 实现前缀 | `ai_native` 仅 enabled/profile/pipeline_dir | **P0：`ai_native.code_prefix`** |
| 引导 | `loop.format_next` 已有 human/run/why/tip | **P0：tip 打印 density** |

---

## 3. 架构铁律

### 3.1 绝对约束

```text
materials.ok → plan.ok → test.ok → code.ok
     └─ gate plan 前：intent-brief 按 density 必产（无 intent.ok 文件）

合 Step / 开 Step N+1（N≥1 已闭合）：
  step-stop → test-*-stepN-regression → verify-*-stepN → gate step

交付（现码）：
  final-regression + change-summary → gate delivery
  ※ 不含 step-stop/verify；若 full 要绑，另开实现项，不得写进「现有绝对约束」假装已有

Agent：
  inventory → contract → runtime(I1) → eval(I2) → delivery(无 delivery.ok)
```

- stamp 仅 `aegisctl gate` 可写。  
- `next` 必须 human/run/why。  
- 跳过留痕：材料用 `--na --reason`；Agent enhance 用 declines；**传统轨无通用 decline 账本**（勿照搬 Agent declines 语义）。

### 3.2 配置真源（单阀推导 · 防耦合）

| 键 | 职责 | 非职责 |
|----|------|--------|
| `ceremony_tier` | **真源**：`.aegis/config.yaml`（`load_tier` 只读此键）→ HITL / `allow_materials_na` 等 | **不是**密度总阀；**不是** `profile.yaml` 里的 `ceremony:` |
| `evidence_density` | **仅**文档颗粒 slim\|guided\|full；覆盖时写 **`.aegis/config.yaml`**（与 ceremony_tier 同层，一处覆盖） | 不改四戳；不覆写 `allow_materials_na`；**不**再在 profile.yaml 另开第二覆盖口 |
| plan `**类型**` | 与 materials na 联立（现码已有） | — |
| `ai_native.profile` | Agent 矩阵 slim\|full | **≠** `evidence_density` |
| `profile.yaml` 的 `ceremony:` / `ceremony: web` | Profile 元数据 / 前端仪式标记 | **`parse_tier('web')` 失败**；**不参与** density 推导 |
| `profile.yaml` 的 `agents:` | 传统角色列表（pm/dev/test/verify） | **≠** 目录 `src/agents/` |

**推导规则（唯一）：**

```text
load_tier(ctx) 读 config.ceremony_tier：
  hotfix    → density 默认 slim
  standard  → density 默认 guided
  regulated → density 默认 full
config.evidence_density 若显式设置 → 覆盖推导
```

实现落点：`resolve_evidence_density(ctx)`（建议 `ceremony.py` 旁或 `project.py`）；`from_root` 缓存只读字段，风格对齐 `_apply_ai_native`（I13 单加载）。

### 3.3 禁止（解耦）

- 拆四戳 / 默认叙事第五 stamp。  
- 按 lane 复制 `_agent_pipeline` 或 `src/agents/`。  
- 证据写入 `src/`；Agent 实现写入 `_agent_pipeline/`。  
- 只改 Rules/文档不改 PlanSpec。  
- 用 `evidence_density` 绕开 `allow_materials_na=False`（standard/regulated）。  
- 传统 brief 文件名做成 `intent-*.md`（与 Agent `_agent_pipeline/intent/intent-*.md` 撞名）。

---

## 4. 证据密度模型

| density | 材料 | 需求计划 (brief) | plan | Step/测/验 |
|---------|------|------------------|------|------------|
| **slim** | 随 ceremony（hotfix 可 na） | plan 文首短节 **或** `N/A — 理由` | 硬 | **维持现码**：单 Step 不强制 stop；多 Step/`gate step` 仍要联动链。**不**要求 delivery 补 stop |
| **guided** | 同 ceremony | **独立** `intent-brief-*.md` 硬 | 硬 + 引用 brief | 合 Step / `gate step` 必齐三件套（现码已具备，强化 next 引导） |
| **full** | 实体材料为主 | 独立 brief 硬 | 硬 + 引用 | 同上；若要 delivery 绑 step 证据 → **单独实现项 U13**，验收前不得宣称 |

形态：slim 合并节；guided/full 分文件（与现 `STEP_STOP_RE` 等模式对齐）。

---

## 5. 短制式

### 5.1 需求计划 — `intent-brief-*.md`（命名隔离）

| 轨 | 路径 | 说明 |
|----|------|------|
| **传统 / 全栈 lane** | `{pipeline_relpath}/<date>/plan/intent-brief-<HHmm>-<slug>.md` | `pipeline_relpath`＝`_aegis_pipeline` 或 `_web_pipeline`（前端实据）；**勿写死只 aegis** |
| **Agent** | `_agent_pipeline/intent/intent-*.md` | 已有 KPI/盘点意向；**不是**本 brief |

slim：等价节写入 `plan-*.md` 文首，标题机读：`# Intent brief`。

**必填字段：**

```markdown
# Intent brief

- **一句话目标**：
- **非目标 / 边界**：
- **可测验收草案**：（2～4 条）
- **风险 / 待决**：（≤3）
- **材料引用**：路径 或 `N/A — <理由>`
```

与 `pm-design-brief-template.md`：**不互相替代**——PM brief 偏设计/Figma；intent-brief 是 Dev `gate plan` 前置理解闸。有 PM 落盘时可在材料引用中挂路径。

`gate plan`：按 density 查存在性+字段；**无** `intent.ok`。

### 5.2 Step 合并包（slim 可选 · 须改代码）

现码只认：

- `step-stop/step-stop-*-step{N}.md`
- `test/test-*-step{N}-regression.md`
- `verify/verify-*-step{N}.md`

**因此「step-packet 零摩擦」不成立。** U8 必须改 `step_chain.py`（或落地时拆成三文件）。P0 **不做** merge packet。

### 5.3 质量门

结论行：`结论：通过|需改进|阻断`（现有）。brief：禁空壳标题。  
注：`CeremonyPolicy.soft_verify` 在 ceremony 有定义，但 **当前无其它模块消费**——不得写「hotfix 已放宽 Verify 机检」。

---

## 6. 双轨同构与落点解耦

```text
                传统 / 全栈 lane              Agent 轨
看下一步         next                        --track ai-native next
证据根           _aegis_pipeline / _web_pipeline   _agent_pipeline（仓根一套）
实现根           profile.business_prefixes    ai_native.code_prefix
闸               .gates                       .agent_gates
```

### 6.1 `src/agents/`（防业务线耦合）

| Profile | `business_prefixes` 实据 | 策略 |
|---------|--------------------------|------|
| minimal | `src/` | `src/agents/` **已落在业务写域内**；code_prefix 用于约定与探针，不必再拆 lane |
| fullstack | `src/server/` + `src/apps/` | **必须**显式加入 `src/agents/`（或把实现放 `src/server/agents/` 并写死唯一前缀）——**禁止** `src/apps/<app>/agents` 每端一份 |
| manufacturing | `src/server/...` 等 | 同上：单一前缀，不按域复制 |

`ai_native.code_prefix` 默认建议：`src/agents`；与 `ai_native.profile`（矩阵 slim/full）分键。

口令对照（教学，不改关键词）：材料已齐↔API已勾选；确认规划↔确认成契；可以开始↔可以接线；gate step↔agent-eval；delivery↔可以部署。

---

## 7. 实现落点

### P0（可开工）

| ID | 项 | 完成定义 |
|----|----|----------|
| U1 | `templates/pipeline/intent-brief-template.md` | 可复制 |
| U2 | PlanSpec：按 density 查 brief | slim=节/N/A；guided/full=文件+字段；**e2e slim 不回归** |
| U3 | `resolve_evidence_density`：`load_tier` 推导 + `config.evidence_density` 覆盖；doctor 已有 `tier` 行旁打印 density | 单真源；挂 `project.from_root` 或 ceremony 旁路 |
| U4 | `_apply_ai_native` 增 `code_prefix`（I13 同法）+ enable/probe 打印 | fullstack：`business_prefixes` 纳入该前缀或改用 `src/server/agents` 唯一前缀 |
| U5 | `format_next` 现有 tip 行追加 density（loop 已 `load_tier`） | 可读 |

### P1

| ID | 项 | 完成定义 |
|----|----|----------|
| U6 | plan 引用 brief/materials | 新功能缺引用 FAIL |
| U7 | next 在 step 阶段强调三件套 | 仅 **Step 验收后的「可以继续」**，不含 STEP0→PLANNING |
| U8 | （可选）merge packet | **改 step_chain**；否则不做 |
| U9 | fullstack walkthrough 补 brief | 可跟 |

### P2

| ID | 项 | 完成定义 |
|----|----|----------|
| U10 | runtime/bundle 引用 code_prefix | 可追 |
| U11 | QUICKSTART 链到本文 | 不膨胀主路径 |
| U12 | dogfood 全栈+Agent 各≥1 | 未完成前默认推导不变 |
| U13 | （可选）full：delivery 查 step 证据 | **显式新增**；默认不做 |

### 不做

- `aegisctl density set`（P0/P1）  
- 新 G/H；ai_native hardened；改四戳名  

---

## 8. 档位路径

```text
solo → apply_solo_mode 设 ceremony=hotfix → density 默认 slim
ceremony set standard → density 默认 guided
ceremony set regulated → density 默认 full
.aegis/config.yaml 中 evidence_density: …  → 显式覆盖
```

```bash
aegisctl doctor   # 已有 tier=…；实现后同屏加 density=
aegisctl next     # tip 含 density
```

---

## 9. 风险

| 风险 | 缓解 |
|------|------|
| brief=第二份 plan | ≤字段列表；只查短关键字 |
| 双阀耦合 | ceremony 只推导；density 单职责 |
| 与 Agent intent 撞名 | 传统仅 `intent-brief-*` |
| fullstack 前缀遗漏 | §6.1 强制单一 agents 根 |
| merge packet 假零摩擦 | P0 不做；U8 改代码 |
| soft_verify 误导 | 标明未消费 |

---

## 10. 决策记录

| 决策 | 选择 |
|------|------|
| 更严 | 按 density，默认不 full |
| 需求计划 | intent-brief + gate plan 前置 |
| 配置 | ceremony→density 推导，可覆盖 |
| Agent 代码 | 单一 `code_prefix`，不按 lane 复制 |
| 引导 | next/go/check |

---

## 11. 审订清单

### v1.1（相对 v1.0）
1. ceremony≠密度总阀 → 单真源推导。  
2. 传统 **`intent-brief-*`**，隔离 Agent `intent/`。  
3. 删除 slim「delivery 补 stop」假承诺。  
4. 删除 packet「零摩擦」。  
5. `ai_native.profile` ≠ evidence_density。  
6. 传统跳过=`--na --reason`。  
7. 「可以继续」仅 Step 验收。  
8. fullstack / `ceremony: web` / soft_verify 未消费。  
9. 禁止按 lane 复制 agents 根。  
10. 去掉 `density set` CLI。

### v1.2（终审 · 相对 v1.1）
11. brief 路径改为 **`{pipeline_relpath}/...`**（含 `_web_pipeline`）。  
12. 写死：**仅** `config.ceremony_tier` 推导；`profile.yaml` 的 `ceremony:` 不参与。  
13. density **覆盖只写 config.yaml**（不开 profile 第二口）。  
14. 解歧：`profile.agents` 角色列表 ≠ `src/agents/` 目录。  
15. U3/U4/U5 落点对齐现码：`load_tier` / `_apply_ai_native` / `format_next` tip。

---

## 12. 相关文档

[GATES.md](./GATES.md) · [STEP0.md](./STEP0.md) · [PRE-DEV-CHAIN.md](./PRE-DEV-CHAIN.md) · [CEREMONY-GUIDE.md](./CEREMONY-GUIDE.md) · [FEATURE-FREEZE.md](./FEATURE-FREEZE.md) · [AI-NATIVE-TRACK.md](./AI-NATIVE-TRACK.md) · [HOSTED-CODING.md](./HOSTED-CODING.md) · [QUICKSTART.md](./QUICKSTART.md)
