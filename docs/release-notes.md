# Unskim 2.0.0 experimental release candidate

Unskim is a modular AI agent skill for learning from video. It combines evidence-aware instructions, host-provided retrieval and interpretation, optional local media utilities, and a reproducible human evaluation kit.

This candidate adopts the Unskim name and `$unskim` invocation for the reconciled Framewise 2.0.0 code. The existing 31-test suite passed locally after renaming.

## Included

- Explicit skill invocation and host-guided processing for video links, authorized local clips, captions and screenshots.
- Timestamped local frame sampling, optional local speech recognition, and caption window filtering.
- Workflows for explanation, factual verification, comparison and personalized practical next steps.
- Automated Python tests, a GitHub Actions workflow, documentation, a generated six-second demonstration and synthetic evaluation scenarios.

## Validation and boundaries

The development checkpoint and release audit report passing automated tests on Python 3.9 and 3.12 on macOS with FFmpeg. Hosted CI is pending publication. The [release audit](release-audit.md) and [consolidated testing report](testing.md) cover live observations, controlled fixtures and open checks.

Social-platform access depends on the host, access permissions and the individual video. The Python URL classifier does not download videos. Public checks included sampled player visuals and caption exports. Platform audio, continuous visual interpretation, automatic selection and independent model comparisons remain unverified.

Unskim 2.0.0 installs alongside YouTube Tutor. See [installation and migration](install.md).

MIT licensed. The project was built with AI-assisted development under a human-defined brief. Please report reproducible findings using synthetic or authorized evidence. Avoid posting private media, paths, transcripts, or credentials.

[Quick start](../README.md) · [Demo](demo.md) · [Security](../SECURITY.md) · [Evaluation protocol](../evals/README.md)
