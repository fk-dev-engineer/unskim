# Unskim

**From content to understanding.**

[![Tests](https://github.com/fk-dev-engineer/unskim/actions/workflows/tests.yml/badge.svg)](https://github.com/fk-dev-engineer/unskim/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Unskim is an open-source, context-aware learning skill for video. It helps a compatible AI agent explain technical demos and lectures, check claims, and propose next steps that fit your goals.

Video explanations can hide where their evidence came from. Unskim labels what the host inspected, what the creator claimed, what was independently verified, and what remains uncertain. It works with supplied captions or screenshots and can use optional local tools for timestamped frames and speech.

> **Try it with a six-second clip.** Six counters change arrangement halfway through. Ask “What changed at 00:03? Explain it to a beginner.” Then ask “What could a sampling algorithm miss here?” The [offline demo](examples/README.md) uses the same evidence for both questions. See the [60-second demo guide](docs/demo.md) for a reproducible visual walkthrough.

## Quick start

An agent skill is a small folder of instructions and tools that Codex can load when you select it. Unskim installs to your personal Codex skills folder. You can start with captions alone. No API key, Python package, or video account is required.

### 1. Install from a terminal or ask Codex

**macOS and Linux** · Run in Terminal. Requires the standard `curl`, `unzip`, and SHA-256 utilities.

```sh
( set -eu; tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT; curl -fsSL --proto '=https' --proto-redir '=https' https://github.com/fk-dev-engineer/unskim/releases/download/v2.0.1/install.sh -o "$tmp/install.sh"; /bin/sh "$tmp/install.sh" )
```

**Windows** · Run in Windows PowerShell 5.1 or PowerShell 7. This is a native install.

```powershell
& { $ErrorActionPreference = 'Stop'; $tmp = Join-Path ([IO.Path]::GetTempPath()) ("unskim-" + [guid]::NewGuid()); $null = New-Item -ItemType Directory -Path $tmp; try { $script = Join-Path $tmp 'install.ps1'; Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/fk-dev-engineer/unskim/releases/download/v2.0.1/install.ps1' -OutFile $script; & $script } finally { Remove-Item -LiteralPath $tmp -Recurse -Force } }
```

Both commands download the installer for a fixed release. The installer checks the archive SHA-256 before copying the skill, uses your user directory, and refuses to overwrite an existing install. You can [read the installer or install manually](docs/install.md) if you prefer to inspect it first or your device blocks scripts.

**Copy into Codex instead**

> Install Unskim from the public repository https://github.com/fk-dev-engineer/unskim using the v2.0.1 release. Read its Quick start, use the installer for my operating system, and respect any sandbox permission requests. Verify that `unskim/SKILL.md` is in my personal Codex skills directory with `name: unskim`. Run the installation checker if Python is already available. Leave any existing skill untouched and tell me how to start a fresh session and select `$unskim`.

### 2. Open a fresh Codex session and try it

Choose **Unskim** in the skills list or type `$unskim`. In Codex CLI, `/skills` lists the installed skills. Restart the host if its list has not refreshed.

> Use $unskim. I only have the captions. At 00:08 the presenter says “time fell from 12 seconds to 9 seconds, a 50% drop.” Is that right? Explain it simply.

The drop is **25%**. The captions supply the numbers for checking the arithmetic. The original measurements and visuals remain unverified.

### 3. Check the installation or add local video tools

With Python 3.9+ installed, run `python3 ~/.agents/skills/unskim/scripts/check_install.py` on macOS or Linux, or `py -3 "$HOME/.agents/skills/unskim/scripts/check_install.py"` on Windows. The checker tests skill files and reports optional tools available to that Python environment. FFmpeg and FFprobe enable local frame extraction. A local speech model and optional Python packages enable transcription. [Installation details and host limits](docs/install.md)

## What each input can support

| Input | Available path | Important boundary |
| --- | --- | --- |
| Captions, screenshots or notes | Analyze the supplied material directly | A screenshot alone gives no narration or continuous motion. For long recordings, [filter captions by time](references/windows.md). |
| Instagram Reel or post, YouTube video or Short, canonical TikTok link | Recognize supported URL formats offline, then try permitted host access | A recognized link does not establish playback. A login wall can end the attempt. [Live checks](docs/platform-tests.md) |
| Direct video URL | A compatible host may resolve an authorized link to media | The Python utility never fetches arbitrary URLs. |
| Authorized local video | Host tools or FFmpeg samples, with optional local speech recognition | Sample times are approximate. The agent must open images before making visual claims. |

There is no bundled video downloader, speech model, account integration or persistent learner database. Local extraction writes private files. A hosted agent may transmit what it inspects. Review the [privacy boundaries](SECURITY.md) before using sensitive material.

Browser checks inspected selected moments from two Instagram items and a YouTube Short, plus an MIT lecture’s opening card. The host exported lecture captions. The checks covered samples and text. Browser audio and continuous visual coverage remain unverified. [Platform results](docs/platform-tests.md)

**Launch limitations.** Access to individual public links depends on the host and the platform. A validated URL or successful page load alone is not evidence of playback or comprehension. Automatic skill selection, broad live-platform compatibility and independent personalization quality are separate behavioral checks. See the [testing report](docs/testing.md) for verified scope and open gaps.

## How it fits together

```mermaid
flowchart LR
    A[Question and source] --> B[Host agent reads SKILL.md]
    B --> C[Existing evidence or native tools]
    B --> D[Optional Python utilities]
    C --> E[Inspect evidence and gaps]
    D --> E
    E --> F[Check claims and adapt explanation]
    F --> G[Answer with coverage]
```

[SKILL.md](SKILL.md) directs the host. [watch.py](scripts/watch.py) prepares evidence and [window.py](scripts/window.py) filters it by time. The host does the interpretation, checks consequential claims against independent sources when available, and explains what remains uncertain. Read the [technical walkthrough](docs/architecture.md) for a worked trace and design trade-offs.

## Review the release

The [GitHub Actions workflow](.github/workflows/tests.yml) checks the native installer, skill paths and automated suite on Ubuntu, macOS and Windows. The automated suite uses synthetic fixtures and needs no transcription model or API key. See [latest runs](https://github.com/fk-dev-engineer/unskim/actions/workflows/tests.yml) for hosted status.

Run these from the extracted project root with Python 3.9 or newer.

```sh
python3 -B -m unittest discover -s tests -v
python3 evals/review.py prompt demo-new
```

The first command tests code. The second prints a scenario for a human to evaluate. A passing test suite alone says little about explanation quality. See [evaluation protocol](evals/README.md), [testing report](docs/testing.md), [release notes](docs/release-notes.md), [release audit](docs/release-audit.md), [contributing](CONTRIBUTING.md), [roadmap](docs/roadmap.md) and [presentation notes](docs/portfolio.md).

## Roadmap and contributions

The next validation priorities are fresh-session skill selection, independent paired-profile evaluation, and longer clips with both audio and visual evidence. See the [roadmap](docs/roadmap.md) for scope. For bug reports or changes, use small synthetic or authorized fixtures and follow the [contribution guide](CONTRIBUTING.md).

## Origin and license

Development used a lead AI coding agent and three specialist agents for retrieval, evaluation and documentation. The [testing report](docs/testing.md) records the checks performed and their limits.

Unskim continues YouTube Tutor by [fk-dev-engineer](https://github.com/fk-dev-engineer), based on release preparation commit `bc6fe73`. The [MIT license](LICENSE) and synthetic counters generator are preserved. The [migration guide](docs/install.md#moving-from-youtube-tutor) covers changes to transcription and sampling. Third-party binaries, packages and model weights are installed separately under their own terms. See [FFmpeg](https://ffmpeg.org/legal.html), [Faster Whisper](https://github.com/SYSTRAN/faster-whisper) and [NumPy](https://numpy.org/doc/stable/license.html).
