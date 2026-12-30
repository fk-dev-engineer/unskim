# Presenting Unskim

These are drafts for review before publication. Use the [test report](testing.md) and [live access log](platform-tests.md) for any claims about a particular host or platform.

## GitHub description

An AI agent skill for learning from videos. Inspect timestamped frames and captions, check claims and tailor explanations with optional local Python and FFmpeg tools.

**Suggested topics** — `agent-skills`, `codex-skills`, `video-analysis`, `multimodal`, `python`, `ffmpeg`, `learning-tools`, `ai-evaluation`

## LinkedIn draft

Use this after publication approval and replace the repository placeholder with the live link. Attach an actual recording from the [demo guide](demo.md).

---

I'm sharing my first public release of **Unskim**, an open-source AI agent skill for learning from videos.

I often find technical demonstrations and short videos that leave me wondering how I can apply what I've learned to my own projects. That inspired me to expand my original YouTube Tutor into Unskim, a skill designed to inspect available video evidence, explain concepts, check claims, and adapt practical recommendations to a user's goals.

I defined the requirements and coordinated a four-agent development workflow in OpenAI Codex, covering architecture, evidence retrieval, reliability testing and documentation. Along the way, I learned about multi-agent orchestration, multimodal evidence, evaluation design, CI and release engineering.

This experimental release includes Python utilities for local video evidence extraction, reproducible evaluation scenarios and automated tests. The local validation passed 31 tests on both Python 3.9 and 3.12. Live video access still depends on the host and platform, and the repository documents what was actually inspected and what remains unverified.

The repository includes a short, reproducible example showing how the same visual evidence can support different learning goals. I'd appreciate feedback on where I can improve Unskim next.

GitHub: https://github.com/fk-dev-engineer/unskim

#ComputerEngineering #AIEngineering #OpenSource #Codex

---

## Technical project summary

Unskim 2.0.0 pairs a modular agent skill with Python utilities for URL classification, FFmpeg frame sampling, optional local speech recognition and time-based evidence selection. The host selects an explanation, comparison, verification or implementation workflow based on the user's goal. The project includes a reproducible visual fixture, behavioral review cases and a record of access limitations. Development used a lead coding agent and three specialist agents coordinated under a human-defined brief.

## Résumé draft

**Unskim | Python, FFmpeg, AI agent skills, evaluation design**

- Defined requirements and acceptance criteria for an AI-assisted redesign of a video tutor into a multimodal learning skill with optional local processing.
- Directed parallel AI workstreams for evidence retrieval, reliability testing and developer documentation, with independent review of access limits and reproducible synthetic cases.

Add personal implementation or testing claims only for work you can demonstrate yourself. Cite measured results with their scope and environment.

## One-minute demo

For exact commands and prompts, see the [60-second recording guide](demo.md).

| Time | Show | Say |
| --- | --- | --- |
| 0–10 s | Both frames from the [offline example](../examples/README.md) | “The clip is silent. Did the total change when the layout changed?” |
| 10–25 s | `frames.json`, then each corresponding JPEG | “The script records when it sampled a frame. The agent has to inspect the image before it can count anything.” |
| 25–40 s | Beginner and developer prompts in separate sessions | “The beginner gets a counting exercise. The developer investigates what an eight-second sampling interval misses. Both can check the same observation.” |
| 40–50 s | A synthetic `route` result beside the access log | “The parser understands this URL shape. This other record tells us what a real attempt actually reached.” |
| 50–60 s | A test result and one unscored behavioral case | “Automated tests check the tools. A reviewer still needs to judge whether the answer fits the learner and the evidence.” |

For a recorded walkthrough, run both prompts first and capture the actual responses. Label any mock response as illustrative. If a host cannot inspect JPEGs, demonstrate the limitation instead.

## Screenshot plan

1. Show the two generated layouts side by side, labeled with approximate sample times and the absence of audio.
2. Pair the diagram in the [walkthrough](architecture.md) with the exact command that produced those images.
3. Crop two answers to the same evidence so their different recommendations are easy to compare.
4. Show the test summary with skips visible and a platform-access row beside it.

Use only synthetic media and fictional profiles. Crop out account menus, local paths, terminal prompts, unrelated windows, credentials and private URLs.

## Questions to answer before presenting

- **Why build a skill?** A capable host already provides reasoning, tool selection and interaction. Small utilities make timestamp selection and media processing reproducible.
- **Why can a valid URL still fail?** Parsing checks syntax. The host may encounter authentication, region limits or a player it cannot inspect.
- **What can a frame prove?** It supports a claim about the visible moment. A denser window reduces uncertainty about transitions. It cannot guarantee continuous coverage.
- **How does personalization work?** The host uses relevant user-supplied or authorized context. The release adds no persistent profile store or trained personalization model.
- **What did the team validate?** Be ready to reproduce one CLI check, explain one partial access attempt and distinguish human judgments from automated pass counts.
- **What did the AI do?** Explain the human brief, the four agent roles, the implementation evidence and what you personally reviewed. AI agent review is not an independent human audit.
