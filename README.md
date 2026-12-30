# Unskim

**From content to understanding.**

[![Tests](https://github.com/fk-dev-engineer/unskim/actions/workflows/tests.yml/badge.svg)](https://github.com/fk-dev-engineer/unskim/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Unskim is an open-source, context-aware learning skill for video. It helps a compatible AI agent explain technical demos and lectures, check claims, and propose next steps that fit your goals.

Video explanations can hide where their evidence came from. Unskim labels what the host inspected, what the creator claimed, what was independently verified, and what remains uncertain. It works with supplied captions or screenshots and can use optional local tools for timestamped frames and speech.

> **Try it with a six-second clip.** Six counters change arrangement halfway through. Ask “What changed at 00:03? Explain it to a beginner.” Then ask “What could a sampling algorithm miss here?” The [offline demo](examples/README.md) uses the same evidence for both questions. See the [60-second demo guide](docs/demo.md) for a reproducible visual walkthrough.

## Quick start

Download or extract the release and open the folder containing `SKILL.md` in a terminal. To install the skill in your personal Codex skill directory on a POSIX shell:

```sh
skill_dir="$HOME/.agents/skills/unskim"
mkdir -p "$HOME/.agents/skills" &&
  mkdir "$skill_dir" &&
  cp -R SKILL.md agents scripts references VERSION LICENSE requirements*.txt "$skill_dir/"
```

The command refuses to overwrite an existing installation. See the [installation guide](docs/install.md) for updates, project-scoped installation, troubleshooting and local dependencies.

1. Start a fresh session in a compatible host. In Codex, explicitly select `$unskim` if both Unskim and YouTube Tutor are installed. The skill works with supplied evidence alone.
2. In Codex, try this example with fictional data. No video account, Python packages, or keys are needed.

   > Use $unskim. I only have the captions. At 00:08 the presenter says “time fell from 12 seconds to 9 seconds, a 50% drop.” Is that right? Explain it simply.

   A grounded answer computes `(12 − 9) / 12 = 25%`. It can check the arithmetic while leaving the original measurements and any on-screen demonstration unverified.
3. For real media, provide a link or an authorized file, your goal, and any practical constraints. The host can use tools it already has. For local extraction, run `python3 scripts/watch.py doctor` and follow the [demo](examples/README.md).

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

The [GitHub Actions workflow](.github/workflows/tests.yml) is configured to run the automated suite on Ubuntu with Python 3.9 and 3.12 on pushes and pull requests. It installs FFmpeg and ffprobe so the local media tests run in both jobs. The suite uses synthetic fixtures and needs no transcription model or API keys. The CI checkpoint recorded 31 tests passing locally on both Python versions. GitHub-hosted execution requires a workflow run on GitHub.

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
