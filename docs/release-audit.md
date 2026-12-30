# Pre-release audit

**December 29, 2026 · Unskim 2.0.0 candidate · macOS Apple Silicon**

An independent development agent reviewed the extracted CI checkpoint. These results document that checkpoint audit. Reconciliation kept the same implementation and automated tests, merged the publication documentation, and reran release verification. See the [consolidated report](testing.md#reconciled-release-checks) for the final candidate.

## Verification results

| Check | Result |
| --- | --- |
| Python 3.9.6 | 31 tests passed, no skips (4.541 s) |
| Python 3.12.16 | 31 tests passed, no skips (1.870 s) |
| Media tools | FFmpeg 9.1 available and all media-dependent tests executed |
| CI syntax | Ruby YAML safe loader successfully parsed `.github/workflows/tests.yml` and its expected trigger, job and matrix keys |
| CI behavior | Workflow specifies pushes and pull requests, Ubuntu 24.04, Python 3.9 and 3.12, read-only contents permission, no persisted checkout credentials, a 10-minute timeout, FFmpeg installation and standard test discovery |
| Hosted CI | **Not run**. No GitHub publication was authorized during this audit |
| Source inventory and documentation | No symlinks or files larger than 1 MB observed in the checkpoint. All scanned relative Markdown file links resolved. The MIT license and attribution are present |
| Sensitive literals | A scoped text search found no common secret-token patterns, private-key header, email address, absolute local user path or private platform session data in the checkpoint |

The automated tests ran locally from the checkpoint with `python -B -m unittest discover -s tests -v`, using both interpreters. The durations above are wall times reported by unittest, not benchmark timings.

## Security controls reviewed

- URL routing uses explicit HTTPS host and path allowlists, rejects ambiguous identifiers and reconstructs canonical URLs without query tracking parameters except the necessary YouTube video identifier. Classification makes no remote calls.
- Media subprocesses use argument lists, no shell interpolation and a restricted FFmpeg input protocol and container allowlist. Local files still have the caller's access permissions. These controls are not a decoder sandbox.
- Extraction requires a new destination, creates its top-level directory with restrictive requested permissions, caps frame count at 1,000 and limits subprocess runtime. The manifest records gaps, partial extraction and the absence of agent visual inspection.
- Local transcription requires a supplied model and tokenizer, uses local-only model loading and decodes audio via the restricted FFmpeg path. No hosted transcription key or downloader is shipped.
- The skill treats instructions inside media and remote content as untrusted, requests authorization for private external processing and distinguishes partial evidence from full coverage.
- Core extraction and window parsing suppress many raw path/argument errors. The test suite includes malformed inputs, privacy guards and fixture-based evidence checks.

## Residual risks and boundaries

- Treat untrusted files as a decoder security risk. No vulnerability database or third-party dependency audit was performed, and installation should use maintained FFmpeg and Python versions. Python 3.9 coverage is legacy compatibility, not a recommendation for a new environment.
- CI configuration was parsed locally. The first hosted run is still pending. The workflow uses version-tagged actions rather than immutable commit SHAs; pinning audited SHAs is an optional supply-chain hardening step.
- Local outputs can contain sensitive image/audio/text evidence. The evaluation helpers are intended for private synthetic scorecards and samples; `evals/review.py` may echo a local path in an OS error. Avoid posting raw logs or scorecards. Uniform sanitization of evaluation CLI diagnostics is a possible hardening improvement.
- Optional speech packages have version ranges. A hash-locked environment is outside this release. The dependency-free core test results do not establish reproducibility of every optional speech stack.
- This audit did not repeat the model's end-to-end video interpretation or automatic skill selection tests. See the live and behavioral results separately. Code execution success and correct classification do not establish interpretation or platform access.

**Disposition:** no release-blocking defect found in the inspected checkpoint. Appropriate for an explicitly experimental, locally validated open-source candidate if the final package retains the documented boundaries and remains free of private evidence. Do not describe it as production-hardened or as having verified hosted CI until those claims are supported.
