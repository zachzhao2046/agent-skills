# Agent Skills

[![ci](https://github.com/zachzhao2046/agent-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/zachzhao2046/agent-skills/actions/workflows/ci.yml)

**一个 skill 一个仓库**，这个仓库只做索引：列出全部 agent skill、给出安装方式，不复制任何 skill 的代码。

每个 skill 仓库都是自包含的——克隆下来，仓库根目录就是 `SKILL.md`，所以 `owner/repo` 这一串本身就是可被安装器识别的标识。

## 技能清单

| Skill | 仓库 | 用途 | 宿主 |
|---|---|---|---|
| **discuss** | [zachzhao2046/discuss](https://github.com/zachzhao2046/discuss) | 多模型圆桌讨论：清单里每个模型独立作答 → 多轮互评 → 全员确认 → 修正一次。产出可以是短结论，也可以是开发文档／架构设计／任务拆分／测试用例／报告／计划 | DSH、Claude Code、Codex、OpenCode、TRAE、Antigravity |

> 新人从 discuss 开始：[分步安装指南（DSH）](https://github.com/zachzhao2046/discuss#快速开始dsh-新人安装指南)——装 skill、勾选模型、新开对话、`/discuss models`、开跑。

## 安装

一键（默认装到 `~/.agents/skills`，DSH / Codex / OpenCode / Antigravity 都扫这个位置）：

```bat
install.cmd                                   :: Windows 推荐，绕过默认脚本策略
install.cmd -Target %USERPROFILE%\.claude\skills   :: Claude Code
install.cmd -Only discuss                     :: 只装一个
```

```powershell
# 或者显式指定（PowerShell 里默认禁止运行 .ps1）
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1 -Target ~/.claude/skills
```

```bash
./install.sh                    # macOS / Linux
./install.sh ~/.claude/skills
./install.sh --only discuss
```

手动装单个：

```bash
git clone https://github.com/zachzhao2046/discuss.git ~/.agents/skills/discuss
```

## 为什么一个 skill 一个仓库

- **可识别**：安装器普遍接受 `owner/repo`，仓库根就是 `SKILL.md`，不用再猜子目录。
- **独立演进**：每个 skill 有自己的版本、issue、license、CI，改一个不会牵连别的。
- **不重复维护**：集合仓库只存 `skills.json` + 索引 + 安装脚本，代码永远只有一份。

## 新增一个 skill

1. 新建仓库 `<name>`，根目录放 `SKILL.md`（frontmatter 至少含 `name`、`description`）。
2. 在 [`skills.json`](./skills.json) 的 `skills` 数组加一条。
3. 在本文档的技能表加一行。
4. `git commit && git push`。

## 发现更多

所有 skill 仓库都打了 `agent-skills` 话题，可以在 <https://github.com/topics/agent-skills> 找到同类项目。

## 许可

本索引仓库 MIT；各 skill 的许可见其自身仓库。
