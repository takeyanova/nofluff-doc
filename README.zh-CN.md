<div align="center">

<h1>nofluff-doc</h1>

<p><em>基于 Linux 内核文档纪律的文档检查器与 Agent Skill，用来打断 AI 的过度语义恶性循环。</em></p>

<p>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/dependencies-zero-2ea44f?style=flat-square" alt="零运行时依赖">
  <img src="https://img.shields.io/badge/rules-NF001--NF007-4b5563?style=flat-square" alt="规则 NF001-NF007">
  <img src="https://img.shields.io/badge/lang-EN%20%7C%20ZH-0969da?style=flat-square" alt="中英双语">
  <img src="https://img.shields.io/badge/license-MIT-informational?style=flat-square" alt="MIT 许可证">
</p>

<p>
  <a href="#为什么需要-nofluff-doc">设计理念</a> ·
  <a href="#核心能力">核心能力</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#cli-参考">CLI 参考</a> ·
  <a href="#agent-skill">Agent Skill</a> ·
  <a href="README.md">English</a>
</p>

</div>

---

`nofluff-doc` 把 Linux 内核文档规范（`Documentation/` 与 `kernel-doc`）落地成两件工具：一个零运行时依赖的中英双语 Markdown/RST 文档检查 CLI，以及一份内置的 Agent Skill（`SKILL.md`），专门约束 AI 在写文档与沉淀 Skill 时进行**消融（ablation）**与**大纲重对齐**。

当前版本只检查文本内容，不解析源码 AST，不校验外部链接，也不核对文档里的 CLI 参数是否与实现代码一致。

## 目录

<details>
<summary>展开目录</summary>

1. [为什么需要 `nofluff-doc`](#为什么需要-nofluff-doc)
2. [核心能力](#核心能力)
3. [项目结构](#项目结构)
4. [快速开始](#快速开始)
5. [CLI 参考](#cli-参考)
6. [内置规则](#内置规则)
7. [Agent Skill](#agent-skill)
8. [自动跳过的非正文内容](#自动跳过的非正文内容)
9. [已知限制](#已知限制)
10. [开发与校验](#开发与校验)
11. [后续计划](#后续计划)
12. [参与贡献](#参与贡献)
13. [许可证](#许可证)

</details>

---

## 为什么需要 `nofluff-doc`

事实上，任何 AI 模型都并不会自己维护好一份文档，甚至写不好一份计划——即使是 SOTA 模型（例如 Opus 5.5、Astra 6.3 或 Carbon）。实际使用里反复出现四个问题：

| 痛点 | 发生了什么 | 对应解法 |
| :--- | :--- | :--- |
| **过度语义恶性循环** | 文档很重要，但只在对话框里让 AI 反复修改只会越来越差（做视频脚本和写文字尤其明显）。每次修正 AI 都会注入过度的语义；下次读取这些过度语义时，它又会做出过度动作，制造更多问题，陷入恶性循环。只有人能守住文档结构。 | 禁止 AI 往文档里堆叠情绪词与夸张语义，用 `nofluff-doc check` 做确定性拦截。 |
| **事后让 AI 总结 Skill 几乎不可用** | 任务改了好几轮后，手动把上下文和最终结果丢给 AI，想让它出一套下次能一次出结果的 Skill，出来的东西几乎没法用。AI 并不知道人类该下怎样的指令，才能让它自己工作得更好。 | 编写 Skill 时不要指望靠一次对话总结直接生成，只保留由人确认过的最小有效约束。 |
| **训练截止日期滞后（在面向 GPT-3.5 写文档）** | 所有 AI 的训练数据里充斥着面向 GPT-3.5 等弱模型写出的文档与提示词。它不知道自己已经聪明到今天的程度，因此会本能地过度解释、过度限制。 | 对 AI 施加明确限制，并在文档真正落盘前强制做一轮**消融（ablation）**，删除所有冗余部分。 |
| **大型任务下的文档漂移** | 小型任务通常问题不大；但文档过多或过大时，过一段时间必然漂移，手动逐行审阅并不现实。 | 隔一段时间或感觉不对时，先由**人与 AI 重新对齐一轮大纲**，再让 AI 照着确认后的大纲去修正漂移的文档。 |

```mermaid
flowchart LR
    subgraph Bad["仅靠对话框迭代（持续退化）"]
        direction LR
        A["AI 修改文档"] --> B["注入过度语义"]
        B --> C["读取时做出过度动作"]
        C --> D["产生更多问题"]
        D --> A
    end

    subgraph Good["人工锚定流程（保持收敛）"]
        direction LR
        E["人与 AI 对齐大纲"] --> F["AI 按事实起草"]
        F --> G["消融删除冗余约束"]
        G --> H["nofluff-doc check --strict"]
    end
```

### 为什么参考 Linux 内核文档风格

一个体感上比较有效的做法，是让 AI 按照 **Linux 内核文档（`Documentation/` 与 `kernel-doc`）** 的风格来写：事实导向、克制、短句直陈、去掉营销修饰。这套风格同样适合用在 **`AGENTS.md`** 上——把给 AI 看的协作规则也写得像内核文档一样精简、只保留硬约束，能明显减少 AI 的过度动作和漂移。

---

## 核心能力

| 模块 | 说明 |
| :--- | :--- |
| **中英双语检查（`NF001`–`NF007`）** | 拦截中英文营销废话、客套过渡语、装饰性表情符号、感叹号以及未处理的占位符。 |
| **语法感知跳过** | 自动跳过围栏代码块、行内代码、HTML 注释、RST 代码块、URL 与 Markdown 图片前导 `!`，降低误报。 |
| **结构化输出** | 支持纯文本（`path:line:col`）和 JSON（`--format json`），退出码稳定（`0` / `1` / `2`），方便接 CI。 |
| **内置 Agent Skill** | 内置 `SKILL.md` 与 `style-guide.md`，包含内核文档规范、消融检查清单与大纲重对齐流程。 |
| **一键安装 Skill** | `nofluff-doc init` 支持直接写入 `.codex/skills/`、`.claude/skills/`、`.agents/skills/`、`.cursor/skills/` 或自定义目录。 |
| **零运行时依赖** | 完全基于 Python >= 3.10 标准库实现。 |

---

## 项目结构

```text
nofluff-doc/
├── .github/workflows/ci.yml        # pytest、ruff 与文档自检
├── src/nofluff_doc/
│   ├── __init__.py
│   ├── checker.py                  # 非正文屏蔽与文件/目录扫描
│   ├── cli.py                      # argparse CLI（check、init、rules）
│   ├── rules.py                    # NF001-NF007 双语正则规则
│   └── data/
│       ├── SKILL.md                # 内置 Agent Skill
│       └── style-guide.md          # 内核风格参考与消融检查清单
├── tests/test_checker.py
├── AGENTS.md
├── CONTRIBUTING.md
├── LICENSE
├── pyproject.toml
├── README.md
└── README.zh-CN.md
```

---

## 快速开始

### 环境要求

- Python >= 3.10

### 安装

使用 `uv` 全局安装为命令行工具（推荐）：

```bash
uv tool install --editable .
```

或使用 `pip`：

```bash
pip install .
```

开发模式安装（包含 `pytest` 与 `ruff`）：

```bash
pip install -e ".[dev]"
```

### 基本用法

```bash
# 检查指定文件或目录
nofluff-doc check README.md docs/

# 严格模式：存在 warning 时同样返回退出码 1
nofluff-doc check docs/ --strict

# 安装内置 Agent Skill 到项目目录
nofluff-doc init --target codex
```

---

## CLI 参考

### `nofluff-doc check <paths...>`

| 参数 | 默认值 | 说明 |
| :--- | :--- | :--- |
| `--format` | `text` | 输出格式：`text` 或 `json`。 |
| `--lang` | `auto` | 规则语言筛选：`auto`、`en` 或 `zh`。 |
| `--ignore` | 空 | 逗号分隔的忽略规则 ID（例如 `NF005,NF006`）。 |
| `--strict` | 关闭 | 存在 warning 时同样返回退出码 `1`。 |

退出码：

- `0`：无 error（开启 `--strict` 时同时要求无 warning）。
- `1`：存在 error，或在 `--strict` 模式下存在 warning。
- `2`：指定的文件或目录不存在。

### `nofluff-doc init`

| 参数 | 默认值 | 说明 |
| :--- | :--- | :--- |
| `--target` | `codex` | 预设目录：`codex`、`claude`、`agents` 或 `cursor`。 |
| `--dest` | 空 | 自定义输出目录（覆盖 `--target`）。 |
| `--force` | 关闭 | 覆盖已存在的 `SKILL.md` 与 `style-guide.md`。 |

预设目录映射：

- `codex` -> `.codex/skills/nofluff-doc`
- `claude` -> `.claude/skills/nofluff-doc`
- `agents` -> `.agents/skills/nofluff-doc`
- `cursor` -> `.cursor/skills/nofluff-doc`

### `nofluff-doc rules`

输出全部内置规则 ID、严重级别、适用语言和简短说明。

---

## 内置规则

| 规则 ID | 级别 | 语言 | 检查内容 |
| :--- | :--- | :--- | :--- |
| `NF001` | warning | `en` | 英文营销或空洞形容词/动词（如 `seamless`、`revolutionary`）。 |
| `NF002` | warning | `en` | 英文口语化过渡或客套套话（如 `in this section, we will`、`hope this helps`）。 |
| `NF003` | warning | `zh` | 中文营销或夸张用语（如 `无缝`、`开箱即用`、`赋能`）。 |
| `NF004` | warning | `zh` | 中文口语化过渡或客套套话（如 `在本节中，我们将`、`话不多说`）。 |
| `NF005` | warning | `both` | 装饰性 Unicode 表情符号。 |
| `NF006` | warning | `both` | 感叹号（`!` 与 `！`）。 |
| `NF007` | error | `both` | 未处理占位符（`TODO`、`TBD`、`FIXME`、`XXX`、`lorem ipsum`）。 |

---

## Agent Skill

内置的 `src/nofluff_doc/data/SKILL.md` 采用按需加载：它在你让 AI 写、改或审文档（`README.md`、`AGENTS.md`、设计文档、`SKILL.md`）时启用，**不会**在每次做完代码任务后擅自跑去写文档。

它约束编程代理遵循五条规则：

1. 面向当前能力较强的模型写作，不再照搬面向 GPT-3.5 的过度解释。
2. 只写事实、前提条件、边界、副作用和退出码，不写夸奖、不逐行翻译代码。
3. 落盘前执行**消融检查**，删掉所有删了也不影响正确性的冗余句子。
4. 被要求把多轮对话整理成 Skill 时，不直接浓缩整段上下文，先由人确认最小有效约束。
5. 大型文档漂移后停止逐句修补：先和人对齐精简大纲，再按大纲修正文档。

全局安装到 Antigravity：

```bash
nofluff-doc init --dest "$HOME/.gemini/config/skills/nofluff-doc"
```

### 常见使用场景

| 场景 | 推荐用法 |
| :--- | :--- |
| **新项目开局** | 先用 `/grill-me`（或几轮问答）把设计决策问清楚，再让 AI 按 `nofluff-doc` 起草 `README.md`、设计说明或 `AGENTS.md`。 |
| **语音输入 / 边做边纠偏后沉淀** | 项目做到阶段性好结果后，不要把整段混乱对话直接丢给 AI 总结；先由你确认真正纠正了方向的那几条约束，再让 AI 按 `nofluff-doc` 写出精简交接文档，方便后续 AI 跟上方向或下次复刻重构。 |
| **大型项目文档漂移** | 停止逐句修补。让 AI 先给出精简大纲，人工确认或修改后，再按大纲重写漂移文档，最后跑 `nofluff-doc check --strict`。 |
| **PR / CI 文档门禁** | 在本地或 GitHub Actions 中运行 `nofluff-doc check docs/ --strict`，拦截营销词、表情符号、感叹号与未处理的占位符。 |

示例提示词：

```text
# 用 /grill-me 对齐设计后
使用 nofluff-doc，根据我们确认的设计决策起草精简的 README.md 和 AGENTS.md。

# 语音输入并反复纠偏、拿到好结果后
使用 nofluff-doc 把本次真正起作用的方向约束和设计取舍沉淀到 docs/handoff.md。
先列出你要保留的最小约束给我确认，再做消融删掉冗余内容。
```

如果想在某个仓库里硬性生效，可以在该仓库的 `AGENTS.md` 里加一句：

```markdown
When creating or modifying docs, apply the `nofluff-doc` skill and run `nofluff-doc check <modified-files> --strict`.
```

---

## 自动跳过的非正文内容

- 围栏代码块（```` ``` ```` 与 `~~~`）
- 行内代码（`` `...` ``）
- HTML 注释（`<!-- ... -->`）
- reStructuredText 的 `.. code-block::` 与 `.. code::` 缩进代码块
- URL 与 Markdown 链接目标地址（保留链接显示文字参与检查）
- Markdown 图片语法 `![alt](path)` 中的前导 `!`

---

## 已知限制

- 规则基于正则匹配。某些被 `NF001` 或 `NF003` 命中的词在特定技术语境下可能合理，可通过 `--ignore` 跳过或改写。
- 不做完整 AST 解析，暂不支持跨行行内代码或无指令的 RST 缩进块。
- 扫描目录时只处理 `.md`、`.markdown` 和 `.rst` 文件。

---

## 开发与校验

```bash
pytest
ruff check src tests
nofluff-doc check README.md README.zh-CN.md AGENTS.md CONTRIBUTING.md src/nofluff_doc/data --strict
```

---

## 后续计划

- 支持在 `pyproject.toml` 的 `[tool.nofluff-doc]` 中配置仓库级忽略规则与自定义词表。
- 增加大纲对比命令，把现有 Markdown 标题树与人工确认的大纲文件做 diff。
- 增加本地相对 Markdown 链接有效性检查。

---

## 参与贡献

请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 和 [AGENTS.md](AGENTS.md)。仅接受范围清晰、通过本地校验的小型 PR。

## 许可证

MIT，见 [LICENSE](LICENSE)。
