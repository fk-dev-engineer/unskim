# Changelog

## 2.0.1 · Installation update

- Added checksummed terminal installers for macOS, Linux, and native Windows PowerShell.
- Added an offline installation checker and a first-run walkthrough for Codex.
- Expanded CI to run installation checks and the existing suite on all three systems.

## 2.0.0 · Release candidate

Unskim succeeds YouTube Tutor. This release changes the invocation name and some defaults.

### Added

- GitHub Actions workflow for Python 3.9 and 3.12 on Ubuntu with FFmpeg. Local workflow validation passed. Hosted CI is pending.
- Release notes, an audit, and a 60-second recording guide using the synthetic demo.

- Host-guided workflows for short clips, technical demonstrations, comparisons, claim checks and personalized recommendations, alongside lesson support.
- Offline link classification with explicit separation between recognizing a URL and retrieving its content.
- A local window utility for finding frame records and overlapping speech in long videos or supplied captions.
- Task-specific references, behavioral scenarios with human scoring and a report separating live observations from simulations.

### Changed

- Adopted Unskim as the public name for the Framewise 2.0.0 candidate. The skill identifier and invocation are now `unskim` and `$unskim`.

- Invoke `$unskim`. The old skill can remain installed independently.
- Local speech recognition requires an explicit local model directory. A plain `local` run avoids automatic model downloads.
- The sampling budget applies across uniform and scene samples. Old scripts expecting separate budgets should inspect the manifest.
- The previous external video service integration is removed. The legacy `youtube` command now classifies YouTube links offline. Old submission flags fail without sending anything.

### Fixed

- Malformed arguments to the caption window utility now return usage guidance with raw argument values omitted.

### Retained

The `doctor`, `local` and `detail` entry points, the synthetic visual example and the MIT notice continue from YouTube Tutor. See [installation and rollback](docs/install.md) and [release checks](docs/testing.md).
