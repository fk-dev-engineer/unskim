# Contributing to Unskim

Start with a specific learner question, the evidence available to the agent and a concrete failure. A small synthetic example usually makes the best regression test.

1. For retrieval changes, update [watch.py](scripts/watch.py), its [reference](references/retrieval.md) and a test that exercises the affected behavior. Keep frame-only use free of Python package dependencies.
2. For teaching or reasoning changes, keep the common instructions in [SKILL.md](SKILL.md) short. Put specialized behavior in the appropriate reference and add a case with a falsifiable expectation to [evals](evals/README.md).
3. Run the checks below from the checkout. Record Python and FFmpeg versions, skipped tests and any untested paths. For multimodal changes, inspect actual samples using the [synthetic demo](examples/README.md).
4. Explain compatibility and consent changes in the [changelog](CHANGELOG.md). Distinguish mocked requests, live access and end-to-end media inspection. Keep generated files and private evidence out of the patch. Follow [SECURITY.md](SECURITY.md) for sensitive reports.

```sh
python3 scripts/watch.py doctor
python3 -m unittest discover -s tests -v
python3 evals/review.py prompt demo-new
```

Before proposing a release, review the staged diff, check links in a fresh extract, verify that the archive excludes credentials, local environments, raw media and personal data, and retain the [MIT notice](LICENSE). Public posting and tagging are separate release decisions.
