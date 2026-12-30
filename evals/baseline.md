# Baseline and review notes

The evaluation agent inspected two distinct predecessors. The installed YouTube Tutor used a compact local extractor. The later public-release source at commit `bc6fe73` already included tests, input restrictions and several error-handling improvements. The project should credit those improvements to the predecessor.

## Offline observations

The reviewer used Python 3.9.6 and FFmpeg 9.1 on macOS. The original release's own command `python3 -B -m unittest discover -s tests -v` reported 13 tests, 11 passed and two optional-dependency skips for NumPy and the Google SDK. Its provider tests used mocks. No credentials, model download or paid call were needed.

For a controlled comparison, use the two-second red-to-blue Matroska fixture defined in [test_watch.py](../tests/test_watch.py). Invoke each version's `scripts/watch.py local` with `--no-audio --max-frames 1` and a fresh output directory. Inspect the manifest and the length of the frame list. Test duplicate video IDs with a synthetic link ending in `watch?v=ABCDEFGHIJK&v=01234567890` and no consent. The old tools reach the consent check. Unskim rejects the ambiguous input during classification.

| Observation | Installed original | Release source bc6fe73 | Unskim candidate |
| --- | --- | --- | --- |
| Frames from the one-frame test | 2 | 2 | 1 |
| Manifest source | Absolute input path | Absolute input path | Generic local label |
| Duplicate video IDs | Accepted at validation | Accepted at validation | Rejected |
| Default local speech policy, from code review | Tries recognition if audio exists | Tries recognition if audio exists | Requires a local model directory |
| Reel handling | Unsupported by YouTube command | No dedicated route | Classifier plus host-guided access |
| User context | Academic lesson emphasis | Academic lesson emphasis | Goal, relevant constraints, conditional advice |

The former versions deliberately used separate budgets for uniform and scene samples. A combined cap is easier to predict, with a trade-off. Once uniform samples fill the budget, the candidate has no slots left for scene cuts. Request a narrower interval for rapid changes.

## What this comparison establishes

The baseline's local and interval commands extracted evidence. Its instructions already called for source limits, prompt-injection resistance and permission to save notes. Unskim extends those instructions and changes executable behavior. Counts from different test suites cannot measure a gain in lesson quality or reasoning accuracy.

For further review, replay the [worked simulations](walkthroughs.md) from their original prompts without exposing the responses to the agent. [The held-out request](forward-test.md) probes a denominator change in a sponsored demo. It provides one example of the integrated decision process. The [release test report](../docs/testing.md) covers live and untested capabilities.
