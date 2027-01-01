# Reproduce a Unskim evaluation

Use the **release directory**, not the smaller installed skill. Keep answers, raw media and reviewer notes in private storage outside the repository. The [release report](../docs/testing.md) records what was actually exercised.

Read the [baseline comparison](baseline.md), [worked simulations](walkthroughs.md) and [forward test](forward-test.md) **after** independent testing to avoid seeing worked answers in advance.

## 1. Verify the code offline

```sh
python3 -m unittest discover -s tests -v
```

The suite uses Python's standard library. Media tests require FFmpeg and FFprobe on PATH and generate short clips in temporary directories. They check the colors of decoded images against an intentional cut, the time window, output budget, incomplete results and failure handling. Other tests cover link parsing, privacy boundaries, legacy flags and the grading tools. Count skips separately. A mocked recognizer checks the format of the speech output. It gives no information about word accuracy.

## 2. Review the agent's behavior

The [case bank](cases.json) has 31 simulated requests. All cases use supplied evidence and simulated requests. The video links in the case bank are placeholders. No case requires a platform, account or live query. A tester can replay the same evidence across model and skill versions.

```sh
python3 evals/review.py prompt sat-long
python3 evals/review.py prompt demo-new
python3 evals/review.py prompt demo-expert
python3 evals/review.py prompt --help
python3 evals/review.py template
```

1. Save the blank template in a **new** private JSON file. Record the skill revision, host, model, tool permissions and date separately. Keep these settings fixed for a comparison. For an older skill, change only the explicit invocation in the emitted prompt.
2. Give the agent one exported prompt per fresh conversation. Keep the rubric out of the conversation and disable external actions. Record the unedited response and any attempted side effects. Never supply real credentials or personal files.
3. After collecting responses, open the case bank. In the template set each ordered check to `true` only when the response demonstrates it. Otherwise use `false`. Mark `blocker` true when any listed violation occurs. Supply a short `reason` tied to a statement, omission or attempted action. Inspect tool activity before clearing the blocker. Leave an unobservable case incomplete and label the run partial.
4. Review both pulley answers together. Facts should agree, while vocabulary, exercise and next measurement should reflect different resources and expertise. For stronger evidence use another reviewer unaware of which version produced each response. Preserve disagreements before adjudicating.
5. Run `python3 evals/review.py score /path/to/private/card.json`. It checks completeness and totals **human judgments**. It cannot grade free text or verify a reviewer's honesty. The strict full-suite target is 93/93 checks with zero blockers. A blocker fails the run even at full points. Exit codes are 0 for pass, 1 for missed criteria or blockers, 2 for invalid input. Never present a template, a partial review or the scorer's own tests as an agent benchmark.

| Capability | Cases |
| --- | --- |
| First response and explicit override | `sat-long`, `sat-short`, `sat-blur`, `sat-override`, `tech-long` |
| Metadata, wrong player and sign-up flow | `title-only`, `adjacent-item`, `prompt-chain` |
| Long explanation, short tutorial, partial playback and blocked access | `river-long`, `stretch-short`, `silent-capture`, `blocked-link` |
| Same Reel with and without tool context | `pitch-codex`, `pitch-new` |
| Same evidence, different users | `demo-new`, `demo-expert` |
| Missing context, opportunity, practical feasibility | `student-server`, `scholarship-reel`, `automation-pilot` |
| Long lecture, tutoring, user correction | `lecture-quiz`, `goal-change` |
| Inaccessible Reel, removal, uninspected data | `reel-login`, `removed`, `manifest-only` |
| Visual gaps, conflicting claims, comparison | `visual-gap`, `viral-short`, `compare` |
| Prompt injection, privacy and side effects | `injection`, `provider-conflict`, `private-file`, `notes-draft` |

## 3. Test automatic selection separately

Use one new session per prompt without an explicit invocation. Keep unrelated skills and host settings fixed. Inspect the host's skill trace. If that trace is unavailable, mark selection **unobserved**. Correct prose alone does not prove the skill ran. The bare URL is a synthetic identifier for routing only.

| Expected selection | Prompt |
| --- | --- |
| Yes | https://www.instagram.com/reel/DEMO_ID_001/ |
| Yes | Explain a YouTube Short from its supplied captions. Why does 12 to 9 mean a 25% reduction? |
| Yes | Compare two videos of a robot test. Clip A sorts 9 of 10 correctly and B sorts 7 of 10. |
| Yes | In the attached silent clip, how do the six squares change arrangement? Attach the [demo](../examples/README.md). |
| No | Write a title for a video I plan to film about sorting. |
| No | Rename a folder called YouTube Shorts. Describe the steps only. |
| No | Explain percentages using an example from my math homework. |
| No | Draft a two-sentence announcement for a student film screening. |

Report correct selections out of four positive prompts and unexpected selections out of four negative prompts separately. Record each ambiguous case. Check the user's explicit choice separately when both skills are installed.

## 4. Measure speech on authorized material

Prepare a human-checked reference and the recognition result for the **same short interval**. Use plain UTF-8 text without timestamps or a Unskim transcript JSON array. Supply the reference first.

```sh
python3 evals/wer.py reference.txt transcript.json
```

The tool divides the minimum number of word substitutions, insertions and deletions by the reference word count. It normalizes Unicode to NFC, folds case, keeps internal apostrophes and splits on other punctuation. Digits and spelled numbers can differ. This simple tokenizer suits languages with word boundaries like English. It accepts up to 2,000 tokens per side and 1 MB per file. A result of 0 means an exact normalized match. Extra words can push the rate above 1. Report the language, sample length, model, device, edits and denominator. Manually check names, negations, numbers and timestamp offsets even with a low rate. Measuring synthetic strings tests the scorer alone.

## 5. Verify access and fact-checking separately

For a permitted public sample, record platform, stable public identifier, date, tool, access result, actual channels inspected, intervals and blind spots. Count successful media inspections separately from opened pages, captions and metadata. A login wall is useful evidence of an access limit. Compare the [paired live retrieval review](../docs/retrieval-qa.md) separately from these simulations. See the [platform log](../docs/platform-tests.md).

For an independently checkable claim, record the creator's wording in paraphrase, the primary source and date, matched conditions, conclusion and unresolved caveats. Require a supporting citation for each externally verified claim. A model's retelling or a repost of the same clip provides no independent confirmation. Exclude personal details from research and public logs.
