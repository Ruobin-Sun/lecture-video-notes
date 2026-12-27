# Lecture Video Notes · 视频同步笔记

一个用于 Codex 的技能。按大学课程的实际授课顺序整理中文 Markdown 笔记，保留英文术语、公式、例题和代码。你可以按时间回看原片，也可以从断点继续整理整门课。

## 安装

在 Codex 对话中发送以下请求。

```text
请用 $skill-installer 从 GitHub 仓库 Ruobin-Sun/lecture-video-notes 安装技能。
使用仓库根目录（--path .），安装名为 lecture-video-notes（--name lecture-video-notes）。
```

也可以用 Git 手动安装到默认技能目录。已有同名目录时，请先核对现有版本并保留自己的修改。

**Windows PowerShell**

```powershell
git clone https://github.com/Ruobin-Sun/lecture-video-notes.git "$HOME\.codex\skills\lecture-video-notes"
```

**macOS / Linux**

```bash
git clone https://github.com/Ruobin-Sun/lecture-video-notes.git "$HOME/.codex/skills/lecture-video-notes"
```

## 试做一讲

把同一版本的录像和带时间的字幕放在一起，替换下方示例路径后发给 Codex。

```text
$lecture-video-notes 用 Standard 模式整理第 1 讲。
课程目录为 D:\Courses\LinearAlgebra，使用其中的 01.mp4 和 01.en.vtt。
按课堂顺序整理，保留英文术语、板书符号和例题步骤。
把独立验算与课堂原话分开，列出尚未核实的内容。
保存到课程目录下的 Lecture-Notes。
```

也可以提供有权访问的课程页面或视频链接，并注明课程、学期和讲次。能否读取画面、音频与字幕取决于当前环境和来源权限。只有无时间逐字稿时，笔记会标注「时间戳待核验」。仅有标题或教材时，先整理待核验清单。

## 选择工作方式

| 模式 | 适用场景 | 检查范围 |
| --- | --- | --- |
| Quick | 预习 | 优先依据可信文本，说明未查看的画面 |
| Standard（默认） | 随课学习 | 字幕、关键画面、重要例题和独立验算 |
| Deep Verification | 精读或审计 | 逐事件复听并核对板书、例题和符号 |

模式指定工作范围。笔记的核验等级由实际取得并判读的证据决定，分为完整核验、部分核验、文本核验和待核验。详见[验收规则](references/qa.md)。

### 常用请求

- **整课**　`$lecture-video-notes 按官方目录整理所附课程，先试做第一讲，再逐讲保存并维护课程索引。`
- **修订**　`$lecture-video-notes 根据新字幕修订第 3 讲的时间戳，保留个人批注。`
- **只审计**　`$lecture-video-notes 深度核验第 5 讲的推导与板书，只报告差异，不改笔记。`
- **续做**　`$lecture-video-notes 检查这个课程目录中的断点及文件变更，继续上次未完成的阶段。`

## 环境与文件

建议使用 Python 3.10 或以上版本。字幕解析、笔记静态检查、备份和断点管理只依赖 Python 标准库。抽帧、音频提取和镜头变化检测需要 FFmpeg，可通过系统 PATH、环境变量 `LVN_FFMPEG` 指定的可执行文件或 Python 包 `imageio-ffmpeg` 提供。媒体探测优先使用 ffprobe。没有 Python 时仍可按技能规范手工整理，并注明未运行的检查。

默认输出位于课程的 `Lecture-Notes/`。修订前先备份，保护个人批注、扩展笔记和学习进度。分享笔记时请先检查课程资料的使用权限，以及本地路径、备份和断点中是否含私人信息。

| 入口 | 用途 |
| --- | --- |
| [SKILL.md](SKILL.md) | 技能入口与任务流程 |
| [单讲模板](assets/lecture-template.md) · [课程索引](assets/course-index-template.md) | 笔记结构 |
| [来源与时间轴](references/sources.md) · [音画复核](references/media.md) | 字幕格式、播放器对时、抽帧与复听 |
| [文件保护与续做](references/workspace.md) | 备份、文件变更检测与断点恢复 |
| [核验矩阵](assets/verification-template.tsv) | 每讲的 20 项核验记录 |
