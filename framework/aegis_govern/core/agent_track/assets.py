"""AI Native 规则/技能安装（enable 时拷贝；不覆盖用户已改文件可选）。"""

from __future__ import annotations

import shutil
from pathlib import Path

from aegis_govern.core.project import FRAMEWORK_ROOT, ProjectContext

_RULE_NAMES = (
    "Aegis-AI-Native.mdc",
    "Aegis-AI-Test.mdc",
    "Aegis-AI-Verify.mdc",
)
_SKILL_NAMES = (
    "agent-inventory.skill.yaml",
    "agent-contract.skill.yaml",
    "agent-eval.skill.yaml",
)


def _copy_file(src: Path, dst: Path, *, overwrite: bool = False) -> bool:
    if not src.is_file():
        return False
    try:
        dst.parent.mkdir(parents=True, exist_ok=True)
    except OSError:
        return False
    if dst.is_file() and not overwrite:
        return False
    try:
        shutil.copy2(src, dst)
    except OSError:
        return False
    return True


def install_ai_native_assets(ctx: ProjectContext, *, overwrite: bool = False) -> list[str]:
    """拷贝 rules → .aegis/cursor/rules（必选）与 .cursor/rules（尽力）；skills → .aegis/skills。"""
    installed: list[str] = []
    rules_src = FRAMEWORK_ROOT / "templates" / "cursor" / "rules"
    skills_src = FRAMEWORK_ROOT / "skills"

    # .aegis 优先（沙箱/无写 .cursor 时仍可落盘）
    rule_dests = [
        ctx.aegis_dir / "cursor" / "rules",
        ctx.root / ".cursor" / "rules",
    ]
    for name in _RULE_NAMES:
        src = rules_src / name
        for dest_dir in rule_dests:
            dst = dest_dir / name
            if _copy_file(src, dst, overwrite=overwrite):
                try:
                    installed.append(str(dst.relative_to(ctx.root)))
                except ValueError:
                    installed.append(str(dst))

    skill_dest = ctx.aegis_dir / "skills"
    for name in _SKILL_NAMES:
        src = skills_src / name
        dst = skill_dest / name
        if _copy_file(src, dst, overwrite=overwrite):
            try:
                installed.append(str(dst.relative_to(ctx.root)))
            except ValueError:
                installed.append(str(dst))

    return installed


def ai_native_rules_present(ctx: ProjectContext) -> bool:
    cursor = ctx.root / ".cursor" / "rules"
    aegis = ctx.aegis_dir / "cursor" / "rules"
    for name in _RULE_NAMES:
        if (cursor / name).is_file() or (aegis / name).is_file():
            continue
        return False
    return True


CODE_PREFIX_README = """# Agent 实现目录（ai_native.code_prefix）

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
"""


def ensure_code_prefix_scaffold(ctx: ProjectContext) -> list[str]:
    """幂等创建 code_prefix 目录 + README（不覆盖已有 README）。

    返回新建相对路径列表，供 enable 日志；已存在则返回空列表。
    """
    created: list[str] = []
    rel = (ctx.ai_native_code_prefix or "src/agents").strip().strip("/")
    if not rel or ".." in Path(rel).parts:
        return created
    root = ctx.root / rel
    existed = root.is_dir()
    try:
        root.mkdir(parents=True, exist_ok=True)
    except OSError:
        return created
    if not existed:
        created.append(f"{rel}/")
    readme = root / "README.md"
    if not readme.is_file():
        try:
            readme.write_text(CODE_PREFIX_README, encoding="utf-8")
            created.append(f"{rel}/README.md")
        except OSError:
            pass
    return created
