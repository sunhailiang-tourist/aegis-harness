# Aegis Harness

**Agentic SDLC 治理控制面** — 管「能不能写、写到哪、何时验、如何留痕」。

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](./LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](./pyproject.toml)
[![Status](https://img.shields.io/badge/status-0.5.2_Alpha-orange.svg)](./framework/docs/CHANGELOG.md)

| | |
|--|--|
| 包 / CLI | `aegis-govern` · **`aegisctl`** |
| 版本 | **0.5.2**（Alpha · [Feature Freeze](./framework/docs/FEATURE-FREEZE.md)） |
| **是** | stamp 门禁 · PolicyEngine · PDR/证据 · MCP/hook 同判决 |
| **不是** | Coding agent · agent loop · 沙箱编排 · 模型路由 |

> 写码仍用 **Cursor / Claude / Codex**；Aegis 挂在外面做**交付治理**。

---

## 为什么用它

AI 写代码很快，但「能不能合入、证据在哪、换 IDE 判决是否一致」往往缺失。  
Aegis 提供 **预执行门禁 + 可审计证据链**，与执行 harness 互补，而不是再做一个 Agent。

---

## 5 分钟上手

```bash
git clone <YOUR_GITHUB_URL>/aegis-harness.git
cd aegis-harness
python3 -m venv .venv && source .venv/bin/activate
pip install -e '.[dev]'

aegisctl new my-app          # git init · solo+hotfix · 尝试 hookd
cd my-app
aegisctl ready               # 须 Doctor OK
aegisctl solo
aegisctl next && aegisctl drive && aegisctl check
```

日常四动词：`solo` · `next` · `go` · `check`（`aegisctl drive` 打印帮助）。  
材料齐后常见：`aegisctl phase set PLANNING` 或 `aegisctl go`。

跳过 daemon：`AEGIS_NO_DAEMON=1` 或 `new --no-daemon`。  
**勿** `--no-git`。

### 陌生人验证（开源前 / 社区）

请**只打开这一页**，计时反馈：

**[framework/docs/STRANGER-BLIND-TEST.md](./framework/docs/STRANGER-BLIND-TEST.md)**

---

## 前后端托管

```bash
aegisctl setup --yes --mode solo --profile fullstack --stack fastapi --stack react-ts .
aegisctl --lane backend next
aegisctl --lane frontend next
```

详见 [HOSTED-CODING](./framework/docs/HOSTED-CODING.md) · [todo-fullstack WALKTHROUGH](./framework/examples/todo-fullstack/WALKTHROUGH.md)

---

## 仓库结构

```text
aegis-harness/
├── framework/     ← 框架（引擎 · 文档 · Pack · 示例）
├── src/           ← 业务占位（setup 后双轨托管）
├── LICENSE · NOTICE · SECURITY · CONTRIBUTING · CODE_OF_CONDUCT
└── pyproject.toml ← 包名 aegis-govern
```

完整树：[MODULE-MAP.md](./MODULE-MAP.md)

| 文档 | 用途 |
|------|------|
| [QUICKSTART](./framework/docs/QUICKSTART.md) | 黄金路径 |
| [CAPABILITY](./framework/docs/CAPABILITY.md) | 是 / 不是 / 硬化面 |
| [FEATURE-FREEZE](./framework/docs/FEATURE-FREEZE.md) | 贡献边界 |
| [PRE-OSS-CHECKLIST](./framework/docs/PRE-OSS-CHECKLIST.md) | 开源门禁 |
| [GITHUB-PUBLISH](./framework/docs/GITHUB-PUBLISH.md) | 维护者首次推送 |

---

## 维护者核验

```bash
pip install -e '.[dev]'
pytest -q
aegisctl gate conformance    # 10/10
aegisctl freeze status       # ACTIVE
```

## 贡献

- **欢迎**：Pack / Profile / 红队用例 / 宿主薄适配 / 文档  
- **不接受**：新开 G/H 内核、自研 agent loop / 沙箱 / 模型路由  
- 详见 [CONTRIBUTING.md](./CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md)  
- 漏洞：[SECURITY.md](./SECURITY.md)

## License

[Apache-2.0](./LICENSE) · [NOTICE](./NOTICE)
