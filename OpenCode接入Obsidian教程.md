---
tags:
  - 教程
  - opencode
  - obsidian
  - AI
created: 2026-08-11
---

# OpenCode 接入 Obsidian 教程

> Obsidian 笔记就是本地 Markdown 文件，OpenCode 可直接读写整个库。本文提供 4 种接入方案，按需选择。

## 方案对比

| 方案 | 难度 | 插件 | 特点 |
| --- | --- | --- | --- |
| ① 库为工作目录 | ⭐ | 无 | 最简，立即能用 |
| ② Obsidian 社区插件 | ⭐⭐ | 是 | 内嵌终端，不离开库 |
| ③ MCP 服务器 | ⭐⭐⭐ | 可选 | 语义搜索、图谱、结构化工具 |
| ④ Agent Skills | ⭐⭐⭐ | 无 | AI 自动整理/归档/提炼笔记 |

推荐：**① + ② 入门，要语义检索加 ③，要自动化加 ④。**

---

## 安装 OpenCode

```powershell
scoop install opencode        # 或 choco install opencode / npm i -g opencode-ai
opencode                       # 首次执行 /connect 粘贴 API Key
```

---

## 方案①：库为工作目录（最简）

```powershell
cd "F:\Obsidian\笔记\ccs\CCS的笔记"
opencode
```

即可让 AI 搜索、整理、重命名、加链接。非交互模式：

```powershell
opencode run "阅读 欢迎.md，帮我总结要点"
```

可选：在库根目录跑 `/init` 生成 `AGENTS.md`，AI 会自动遵守你的笔记约定。

---

## 方案②：Obsidian 社区插件

设置 → 第三方插件 → 浏览 → 搜索 **OpenCode** → 安装启用。

- `Ctrl+P` → **"OpenCode: Open Terminal"** 打开内嵌终端（默认在库根目录启动）
- `Ctrl+P` → **"OpenCode: Open Sessions"** 浏览/恢复历史会话、导出对话为笔记
- 文件可从侧栏**拖进终端**生成 `@路径` 引用

> ⚠️ Windows 为 Beta（需 Node.js 在 PATH），Linux 最稳。

---

## 方案③：MCP 服务器

在库根目录建 `opencode.json`，任选一个 MCP：

**A. `mcp-obsidian`**（需 Obsidian 运行 + Local REST API 插件）：

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "obsidian": {
      "type": "local",
      "command": ["npx", "-y", "mcp-obsidian"],
      "environment": {
        "OBSIDIAN_HOST": "127.0.0.1",
        "OBSIDIAN_PORT": "27124",
        "OBSIDIAN_API_KEY": "你的Key"
      }
    }
  }
}
```

**B. `obsidian-codex-mcp`**（无需插件，直接读写文件，Python 3.10+）：`command: ["python","-m","obsidian_codex_mcp"]`，加 `OBSIDIAN_VAULT_PATH` 指向库目录。

**C. `enquire-mcp`**（大型库语义检索，44 工具）：`npm i -g @oomkapwn/enquire-mcp`，`enquire-mcp serve --vault <库路径> --persistent-index --enable-reranker --use-hnsw`。写入需 `--enable-write`，默认只读。

配置后重启 OpenCode，`opencode mcp list` 验证。

---

## 方案④：Agent Skills

让 AI 学会"整理笔记"的指令包。可复用开源工作流：

```powershell
git clone https://github.com/r007b34r/opencode-obsidian-knowledge-workflow
Copy-Item -Recurse ".\...\skills\*" "$HOME\.config\opencode\skills\"
```

也可自建：`~/.config/opencode/skills/<name>/SKILL.md`（含 `name` + `description` frontmatter），或放项目级 `.opencode/skills/`。

---

## 命令速查

```powershell
opencode                  # 交互 TUI
opencode run "提示词"      # 一次性执行
opencode -c               # 继续上次会话
opencode mcp list         # 查看 MCP 状态
/connect  /init  /undo    # 配置模型 / 生成AGENTS.md / 撤销
```

---

## 相关链接

- OpenCode 文档：<https://opencode.ai/docs>
- MCP 文档：<https://opencode.ai/docs/mcp-servers>
- 插件：<https://github.com/kriss-spy/obsidian-opencode>
- obsidian-codex-mcp：<https://github.com/dot-RealityTest/obsidian-codex-mcp>
- enquire-mcp：<https://github.com/oomkapwn/enquire-mcp>
- 知识工作流：<https://github.com/r007b34r/opencode-obsidian-knowledge-workflow>
