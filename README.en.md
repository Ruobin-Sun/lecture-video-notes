# Lecture Video Notes

[简体中文](README.md) · **English**  [![MIT License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Turn lecture recordings, captions, and board work into Markdown notes for Obsidian with this Codex skill. Follow the instructor’s sequence, including worked examples, formulas, and code demos. Once the video version and timestamps match, you can jump from the notes to the relevant moment on YouTube.

> **Sample note** · Based on synthetic captions for illustration.
>
> **00:02.500–00:05 | Evaluating a function**
>
> The instructor gives $f(x)=2x+1$ and evaluates it at $x=3$ to get $f(3)=7$.
>
> **Independent check** $2\times 3+1=7$.
>
> **Evidence** Caption 2 was checked. Audio and board work are still unverified.

## Quick start

### 1. Install the skill

Send this request to Codex. The skill entry point, [SKILL.md](SKILL.md), lives at the root of the repository.

```text
Use $skill-installer to install Ruobin-Sun/lecture-video-notes from GitHub.
Use --path . --name lecture-video-notes
```

<details>
<summary>Install manually with Git in the default skills directory</summary>

If the directory already exists, preserve any local edits before updating. Choose the command for your operating system.

**Windows PowerShell**

```powershell
git clone https://github.com/Ruobin-Sun/lecture-video-notes.git "$HOME\.codex\skills\lecture-video-notes"
```

**macOS / Linux**

```bash
git clone https://github.com/Ruobin-Sun/lecture-video-notes.git "$HOME/.codex/skills/lecture-video-notes"
```

</details>

### 2. Take notes on one lecture

Place the recording and matching captions in your course folder. Replace the path and filenames below, then send the prompt to Codex. **The default output language is Simplified Chinese.** Ask for English explicitly, as in this example.

```text
$lecture-video-notes Write the notes for Linear Algebra Lecture 1 in English.
Use Standard mode with 01.mp4 and 01.en.vtt in D:\Courses\LinearAlgebra.
Follow the lecture in order. Keep the instructor’s notation and each step
of the worked examples. Label independent checks separately and flag
anything that needs another look.
Save the notes in the course folder under Lecture-Notes.
```

**Only have a link?** Share an official course page or video URL you can access, along with the term, lecture number, and output folder. If Codex cannot access the recording, try supplying matching SRT or VTT captions. With an untimed transcript, the skill follows the text and marks timestamps as unverified. With only a title or textbook, it lists what still needs verification.

### 3. Find your notes

Open `Lecture-Notes/` in the course folder. Each lecture note includes a timeline, the material covered, and a summary of what was checked. For a full course, start with the [course index](assets/course-index-template.md). Each lecture also has a [verification checklist](assets/verification-template.tsv) with evidence, open questions, and next steps.

## Choose a verification mode

| Mode | Best for | What Codex checks |
| --- | --- | --- |
| Quick | Previewing a lecture | Uses reliable text and flags visuals it did not inspect |
| **Standard** (default) | Studying alongside a video | Compares captions with key frames and independently checks important examples |
| Deep Verification | Auditing a lecture | Reviews audio, board work, derivations, code, and corrections event by event |

The final rating depends on the evidence actually reviewed. For example, even in Deep Verification mode, reliable captions alone support only **text verification**. The four ratings are fully verified, partially verified, text verified, and pending verification. See the [verification criteria](references/qa.md).

## More prompts

Use these in the relevant course folder. Add “Write in English” whenever you want English output.

| Task | Prompt |
| --- | --- |
| Full course | `$lecture-video-notes Follow the attached official syllabus. Check one sample lecture first, then save each lecture and update the index.` |
| Correct timestamps | `$lecture-video-notes Update the timestamps and navigation for Lecture 3 using the new captions. Preserve my annotations.` |
| Audit only | `$lecture-video-notes Use Deep Verification on Lecture 5. Report differences between the notes and the board work, with timestamps. Leave the notes unchanged.` |
| Resume | `$lecture-video-notes Check the latest checkpoint and any file changes, then resume the unfinished stage.` |

## Requirements and file protection

- **Python 3.10+** is recommended. [Caption parsing and timing](references/sources.md), static checks, backups, and checkpoints use only the standard library. Without Python, Codex can still organize notes manually and report skipped checks.
- **FFmpeg** is required for [frame extraction, audio clips, and scene detection](references/media.md). Add it to `PATH`, set `LVN_FFMPEG` to the executable path, or install `imageio-ffmpeg`. The media script uses `ffprobe` for metadata when available.
- **File protection** includes backups before revisions and preserves personal annotations, extended notes, and study progress. Before sharing, check your rights to the course materials and inspect backups and checkpoints for private paths or content. See [backups and recovery](references/workspace.md).

The [lecture template](assets/lecture-template.md), [writing guide](references/writing.md), and [subject guides](references/disciplines.md) are in Chinese.

## License

Released under the [MIT License](LICENSE). Copyright © 2026 Ruobin-Sun.
