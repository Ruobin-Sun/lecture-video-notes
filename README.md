# Lecture Video Notes · 视频同步笔记

**简体中文** · [English](README.en.md) · [![MIT 许可证](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

用 Codex 把课程录像、字幕和板书整理成适合在 Obsidian 中阅读的 Markdown 笔记。笔记跟着老师的讲授顺序走，保留公式、例题步骤和代码演示。视频版本和时间轴核对后，可以从笔记直接跳回对应的 YouTube 片段。

> **笔记示例** · 以下内容来自模拟字幕，仅演示格式。
>
> **00:02.500–00:05｜代入求值**
>
> 课堂例题给出 $f(x)=2x+1$，取 $x=3$，得到 $f(3)=7$。
>
> **独立验算**　$2\times 3+1=7$。
>
> **核验范围**　已核对字幕第 2 条，尚未复听或查看板书。

## 快速开始

### 1. 安装技能

在 Codex 对话中发送下面的请求。技能入口 [SKILL.md](SKILL.md) 位于仓库根目录。

```text
请用 $skill-installer 从 GitHub 安装 Ruobin-Sun/lecture-video-notes。
安装参数为 --path . --name lecture-video-notes
```

<details>
<summary>用 Git 手动安装到默认技能目录</summary>

如果已有同名目录，请先保留自己的修改。按操作系统选择一条命令。

**Windows PowerShell**

```powershell
git clone https://github.com/Ruobin-Sun/lecture-video-notes.git "$HOME\.codex\skills\lecture-video-notes"
```

**macOS / Linux**

```bash
git clone https://github.com/Ruobin-Sun/lecture-video-notes.git "$HOME/.codex/skills/lecture-video-notes"
```

</details>

### 2. 整理第一讲

将同一版本的录像和字幕放在课程目录中。把示例路径和文件名换成自己的，再将下面的提示词发给 Codex。

```text
$lecture-video-notes 用 Standard 模式整理线性代数第 1 讲。
课程目录为 D:\Courses\LinearAlgebra，使用 01.mp4 和 01.en.vtt。
按授课顺序编写中文笔记，保留英文术语、板书符号和例题步骤。
将独立验算与课堂讲解分开，注明哪些内容还需回看。
保存到课程目录下的 Lecture-Notes 文件夹。
```

**只有课程链接？** 可以提供你有权访问的官方课程页或视频链接，并注明学期、讲次和保存位置。若无法读取音视频，可补充同版本的 SRT 或 VTT 字幕。只有无时间逐字稿时，技能会按原文顺序整理，标注「时间戳待核验」。仅有标题或教材时，先列出待核验清单。

### 3. 查看结果

打开课程目录下的 `Lecture-Notes/`。单讲笔记包含时间轴导航、课堂内容和核验范围。整课任务另有[课程索引](assets/course-index-template.md)。每讲的[核验矩阵](assets/verification-template.tsv)记录证据、疑点和下一步。

## 选择核验模式

| 模式 | 适合 | 如何核对 |
| --- | --- | --- |
| Quick | 课前预习 | 优先使用可信文本，注明未查看的画面 |
| **Standard**（默认） | 跟课学习 | 对照字幕和关键画面，复核重要例题并独立验算 |
| Deep Verification | 精读或审计 | 逐段复听，核对板书、推导、代码和课堂纠错 |

核验等级取决于实际检查过的材料。即使选择 Deep Verification，若只有可信字幕，最高也只能标为「文本核验」。完整核验、部分核验、文本核验和待核验的判定条件见[验收规则](references/qa.md)。

## 更多用法

在对应课程目录中向 Codex 发送以下请求。

| 任务 | 提示词 |
| --- | --- |
| 整门课 | `$lecture-video-notes 按所附官方目录整理整门课。先试做一讲，再逐讲保存并更新索引。` |
| 修订时间戳 | `$lecture-video-notes 用新字幕修订第 3 讲的时间戳和导航，保留我的批注。` |
| 只做审计 | `$lecture-video-notes 深度核验第 5 讲的板书和推导，只列出差异及回看位置，不改笔记。` |
| 断点续做 | `$lecture-video-notes 检查断点和文件变更，从上次未完成的阶段继续。` |

## 环境与文件保护

- **Python 3.10+**（推荐）　[字幕解析与对时](references/sources.md)、静态检查、备份和断点管理只用标准库。没有 Python 时仍可手工整理，并注明跳过的检查。
- **FFmpeg**　[抽帧、提取音频和检测镜头变化](references/media.md)需要 FFmpeg。可将其加入 `PATH`，将 `LVN_FFMPEG` 设为可执行文件路径，或安装 `imageio-ffmpeg`。读取媒体信息时优先用 `ffprobe`。
- **文件保护**　修订前先备份，保留个人批注、扩展笔记和学习进度。分享前请检查课程资料的使用权限，以及备份和断点中是否包含私人路径或内容。详见[文件保护与续做](references/workspace.md)。

[单讲模板](assets/lecture-template.md) · [编写规范](references/writing.md) · [学科规范](references/disciplines.md)

## 许可证

本项目采用 [MIT 许可证](LICENSE)。Copyright © 2026 Ruobin-Sun.
