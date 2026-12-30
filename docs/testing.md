# Unskim 2.0.0 release validation

**December 29, 2026 · macOS on Apple Silicon · release candidate**

The development and media checks below were performed on the Framewise 2.0.0 candidate, before the Unskim rename. The rename keeps the same processing behavior and version. All 31 tests passed again after renaming on Python 3.9.6 with FFmpeg 9.1 on macOS.

The release contains the Unskim skill, the two Python utilities, install and migration guides, a synthetic visual demo, and a reproducible evaluation kit. The original YouTube Tutor installation and its rollback archive were checked separately.

## Verified in this environment

| Check | Result and scope |
| --- | --- |
| Automated tests | **31 passed** on Python 3.9.6 and **31 passed** on Python 3.12.16 with FFmpeg and FFprobe 9.1. With the media tools absent from PATH, **20 passed and 11 skipped** as expected. The media tests generated fixtures, decoded JPEGs and checked their actual pixel colors. |
| Installation and discovery | The install instructions worked from a fresh extraction with a temporary home path containing spaces. A second install refused to overwrite the first. The skill frontmatter validator passed. The local Codex app-server listed the then-installed Framewise skill and YouTube Tutor as enabled. Discovery verifies registration. It provides no evidence of which skill a model selects for a prompt. |
| Offline speech recognition | The locally installed Python 3.12 environment passed `pip check`. Faster Whisper 1.2.1 and CTranslate2 4.9.1 ran the local English `tiny.en` model on CPU. The source was a 16-second test file with an approximately 11-second historical speech excerpt. The recognizer produced two ordered segments covering 0–8 and 8–11 seconds, with 0 word edits against a 22-word reference. This single sample gives no estimate for other speakers, languages, noise or timing accuracy. [Reference text source](https://www.archives.gov/milestone-documents/president-john-f-kennedys-inaugural-address) |
| Evidence inspection | The synthetic clip showed two rows of three yellow squares followed by three rows of two blue squares. The narrow extraction bracketed the change between the 2.5 and 3.0 second samples. A synthetic cue claiming eight squares overlapped the 3.0 second frame, which showed six. |
| Live Reel and Short | The browser played one public Reel and one engineering Short. The closeout replay used new moving frames and bilingual captions to interpret how the Reel introduced its topic. These were partial visual observations. Both examples lack reviewed audio and complete visual coverage. [Platform access and exact observations](platform-tests.md) |
| Long video | The host exported captions for the 52:14 MIT lecture. The window utility parsed the export and selected cues around 5:20–5:42, where the captions introduce row dot products. The reviewer visually checked the opening card only. The export and index exercise timestamp handling. They leave transcript accuracy and continuous comprehension open. [Platform log](platform-tests.md) |
| Archive | The versioned ZIP was checked against the audited source, extracted into a fresh directory, and used for a new installation, a duplicate-install check, a local visual and caption smoke test, the full Python suite and the evaluation prompt exporter. The public archive excludes the prior YouTube Tutor backup. |

The offline transcription package was installed from previously cached wheels into a dedicated environment. The source archive carries requirements only. Fresh online dependency resolution, package advisories and support on Linux or Windows were outside this validation.

## Targeted behavioral checks

**Reel interpretation, explicit workflow.** In the closeout browser replay, an optional sign-up overlay had a visible close button. Three samples from the signed-out player showed an appliance-interior view and a presenter in green scrubs. The bilingual captions introduced a question about why scientists would warm hamsters in microwaves. The brief interpretation was that the video uses a staged appliance shot and a presenter to pose a historical science question. The frames and captions establish the presentation, with real experimental outcomes unverified. The player was muted. No timestamps were visible. The reviewer followed the Unskim retrieval guide explicitly in the development session. This proves the manual path from that URL to a grounded interpretation in this host.

**Automatic selection, blocked in fresh sessions.** The discovery query succeeded. A fresh, read-only Codex CLI run of a video question without a skill name failed during app-server initialization with “Operation not permitted,” before any model turn or skill trace. Setting scratch state and log locations did not fix startup. A standalone app-server retry also exited before a model turn. The negative-control prompt and selection rate remain unmeasured.

**Personalization, manual paired-profile replay.** Both fictional users supplied the same two still descriptions. A caption claimed the packing workflow reduced errors. The stills showed six errors in 120 orders at about 0:04 and three in 30 orders at about 0:09. Both responses kept the decision and evidence stable. The observed error rate rose from 5% to 10%, and the unequal batches left causation unresolved.

- **Beginner, twenty minutes, paper, zero budget.** Explain the result as five versus ten errors per 100 orders at the observed rates. Keep the current process. Draw ten fictional orders with known answers and rehearse a simple checklist on paper. Record any mistakes for a later comparison.
- **Warehouse lead, existing batch tracking.** Defer rollout. Compare the current and proposed methods on equal, comparable batches, and include every order. Use errors per 100 orders as the primary metric and record packing time to detect a speed trade-off. Match order mix and document any rework.

This was a same-session, non-blind application of the installed guidance. The fresh-session CLI blocker also prevented an independent paired run. The evaluation kit contains 17 synthetic cases, one separately supplied forward test and a human scorecard. No aggregate model performance score was produced. [Replay protocol](../evals/README.md) · [Forward test](../evals/forward-test.md)

## Source audit and privacy

- Reviewed the release file list, UTF-8 text, relative documentation links, executable entry points and dependencies. The license and the synthetic demo generator match the predecessor at `bc6fe73`. The archive contains source and documentation, with no environment, wheel, model weight, media, transcript export, private path, personal profile, credential or raw session log.
- URL routines classify selected HTTPS shapes offline and strip tracking parameters. The local decoder accepts named demuxers and the file protocol. FFmpeg still has the caller’s local permissions. Process trusted inputs and protect the evidence folders.
- The audit found that `window.py` could echo malformed argument values through argparse. It now uses generic argument errors and full flag spellings. A regression test checks that a synthetic private value and local path are absent from the error streams. The installed copy was updated to match.
- Optional speech processing uses supplied local weights. The host’s data and retention behavior still applies to anything it inspects. No hosted provider SDK, credentials workflow or built-in downloader is shipped. [Security guidance](../SECURITY.md) · [Migration guide](install.md#moving-from-youtube-tutor)

## Reproduce and extend

Run from the extracted project folder.

```sh
python3 -B -m unittest discover -s tests -v
python3 scripts/watch.py doctor
python3 scripts/watch.py route 'https://www.instagram.com/reel/Example123/'
python3 evals/review.py prompt demo-new
```

Use the [installation guide](install.md) and [six-second demo](../examples/README.md) for the install and media smoke checks. Platform audio, full-length visual reasoning, live TikTok and Instagram post playback, direct-file URL behavior across hosts, automatic skill selection and blind personalization accuracy remain unverified.

**Astra High review priorities.** Run fresh-session selection tests with observable traces and both skills installed. Independently judge paired-profile responses and check whether privacy constraints and uncertainty survive difficult prompts. Review a longer, authorized Reel or lecture with both audio and frames, especially where captions disagree with visible evidence. Decide whether caption and visual disagreement requires workflow changes using those results. [Development roadmap](roadmap.md)

## Reconciled release checks

The original release and CI checkpoint have identical runtime code and test files. The CI checkpoint adds the GitHub Actions workflow and a README update. A later launch draft contributes the [audit](release-audit.md), [release notes](release-notes.md), [recording guide](demo.md), and updated public-facing copy. Its runtime differences were limited to two help strings. The reconciled candidate retains the original runtime and version 2.0.0. The checked source archives remain available separately.

All 31 tests passed on Python 3.9.6 and 3.12.16 with FFmpeg 9.1 on macOS. The GitHub workflow parsed locally and specifies those two Python minor versions on Ubuntu. GitHub-hosted execution is pending. The reconciled ZIP passed a fresh install, overwrite refusal, the generated video and caption window checks, and the complete suite. Generated assets, private evidence and raw conversation data are excluded.

### Recovered live and fixture observations

- A separate Codex session explicitly invoked the predecessor skill on the [Columbia Instagram post](https://www.instagram.com/p/Dg7IVgjTfRT/). Its report records sampled frames and visible captions over a roughly 90-second clip, with cited examples from approximately 0:06 to 1:14. The dashboard showed machine metrics, while the overlay reported job counts. The host used those observations to explain job scheduling and suggest a small, personalized starting project. The session had no audio. This is a qualitative case from one host and one clip. The report did not establish scheduling internals or performance gains.
- During later launch preparation, one fresh Instagram attempt encountered an access restriction. This result and the earlier playable samples reflect different access attempts. [Platform details](platform-tests.md)
- The launch scratch evidence recorded frames and speech segments on controlled clips. A separate six-second run returned frames and an empty transcript despite an audio track. There was no independent word-accuracy score for those runs. The earlier 22-word check above remains the quantified speech result. A comparative launch benchmark and a recorded public demo were still pending when the draft paused.
