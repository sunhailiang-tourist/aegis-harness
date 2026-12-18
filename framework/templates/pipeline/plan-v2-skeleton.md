# 预开发说明：skeleton-walkthrough

> **填空即可过门**：复制到 `_aegis_pipeline/…/plan/plan-*.md` 后改标题/路径；类型=Bug修复 允许材料 N/A。

- **类型**：Bug修复
- **材料准入**：N/A（skeleton）

# Intent brief

- **一句话目标**：skeleton 最小改动可过门
- **非目标 / 边界**：不扩业务域
- **可测验收草案**：greet 返回非空
- **风险 / 待决**：无
- **材料引用**：N/A — skeleton/hotfix

## 4. Step 总览

| Step | 名称 | AC |
|------|------|-----|
| 1 | skeleton 最小改动 | G-01 |

### Step 1 — skeleton 最小改动

#### 函数

| 函数 | 说明 |
|------|------|
| `greet` | 返回固定文案 |

#### 文件落位

| 路径 | 说明 |
|------|------|
| `src/minapp/core.py` | 实现 greet |

#### 入参

| 名 | 类型 | 说明 |
|----|------|------|
| （无） | — | — |

#### 返回

| 类型 | 说明 |
|------|------|
| `str` | 非空问候语 |

- AC-01：`greet()` 返回非空字符串
