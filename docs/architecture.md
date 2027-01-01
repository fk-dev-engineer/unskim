# How Unskim turns video into an answer

Unskim has two layers. A **host agent** follows [SKILL.md](../SKILL.md), chooses tools, interprets evidence and explains the result. The **Python pipeline** acquires authorized inputs, extracts JPEGs and indexes timed captions for reuse. Calling the utilities alone produces no personalized lesson.

## Acquisition in the working tree

`watch.py acquire` dispatches to [platform and input adapters](../references/retrieval.md#acquisition-adapters). It sends authorized local and direct media through the existing decoder. The host can hand off authorized timed captions, rendered frames or media using a receipt. The pipeline stages inputs privately, publishes an evidence manifest and indexes samples for `window.py`. See [validation and limits](acquisition-validation.md).

## Retrieval decisions in the working tree

The host selects and operates authorized tools. The offline `watch.py plan` command accepts fixed labels for availability, identity, observed channels, attempts and barriers. It returns a next action and the maximum supported answer scope. The agent still has to inspect the actual material and assess sufficiency. The planner cannot attest that a frame was read or enforce what a language model says. See the [decision sequence](../references/retrieval.md) and [live checks](retrieval-qa.md).

## Trace a single question

> “At the cut, did they add any squares? Teach me how to tell.”

Use the [six-second counters example](../examples/README.md). It supplies a controlled answer and makes the limits of sampling visible.

1. **Choose the task.** The last sentence calls for an explanation. Counting requires images. Speech recognition would add nothing to this silent clip.
2. **Choose evidence.** If the host can inspect the authorized clip directly, it can start there. Otherwise, run `watch.py local` with a three-second interval and scene detection off for this known example.
3. **Separate extraction from inspection.** The index contains entries such as `{"seconds": 3.0, "file": "frames/00001.jpg"}`. This establishes a requested sample time and file location. Open the JPEG to identify three rows of two blue squares.
4. **Compare.** The earlier image has two rows of three yellow squares. Calculate both totals. The frames support “six before and six after.” They do not rule out a transient change between samples. Request `detail` if that distinction matters.
5. **Adapt.** A beginner can count rows and draw another grouping. A developer can test what a longer sampling interval misses. Both answers must preserve the count and the limits of the observations.
6. **Report coverage.** “I compared images at approximately 0 and 3 seconds. Both show six squares. The clip has no audio track.” Add the finer window only if those samples were inspected.

## Where the decisions live

```mermaid
flowchart TD
    U[User goal and authorized source] --> H[Host reads SKILL.md]
    H --> Q{Relevant evidence already supplied?}
    Q -->|Yes| I[Inspect only what the question needs]
    Q -->|No| R[Check available tools and permissions]
    R --> N[Native access to file or public player]
    R --> L[Local watch.py with FFprobe and FFmpeg]
    N -->|Observed media or captions| I
    N -->|Blocked| B[Report limit and use existing context]
    L --> M[Manifest, frame index, images and optional speech]
    M --> W[Optional window.py time filter]
    W --> I
    I --> C[Resolve discrepancies and verify material claims]
    C --> A[Answer for this user and disclose coverage]
```

The arrows show alternatives. Only a host with the relevant tools and permission can take a given branch. The Markdown skill gives instructions to an AI model. It cannot enforce the host's permissions or guarantee model compliance.

The short entry point loads the [retrieval guide](../references/retrieval.md), [window guide](../references/windows.md), [reasoning guide](../references/reasoning.md) or [teaching guide](../references/teaching.md) when the question calls for it. This keeps a simple caption question independent of FFmpeg and speech setup.

## What the code does

### Classify a URL

`watch.py route` checks the scheme, host and platform-specific identifier and constructs a canonical URL without contacting the platform. A copied link's tracking query can disappear during canonicalization. Preserve a user-requested timestamp separately. `classified_only` says nothing about whether the asset is public, still available or playable.

For a Reel, a host with permitted public access should attempt the content. A creator description may support a statement about what the creator claims. If audio fails, continue with available frames, captions and transcripts. If the demonstration is unavailable, explain only what accessible evidence supports. A generic downloader would add platform-specific maintenance, network exposure and unresolved permissions without solving the underlying question of what was actually inspected.

### Budget the frames

`watch.py local` asks FFprobe for streams and duration. It spaces uniform samples across the selected interval. The effective step is the larger of the requested interval and the window length divided by the frame budget. For a one-hour clip at the default 240-frame limit, an eight-second request becomes a fifteen-second step. Uniform samples consume all 240 slots in that case.

Where slots remain, scene detection can add candidate changes away from existing samples. A gradual change may never trigger the detector. Fine details can vanish between images. `detail` narrows the time range and uses a smaller default interval. Repeated seeking and decoding have a time cost even for a small final image set.

### Align speech and images

With a local model explicitly supplied, FFmpeg decodes the first audio stream to mono 16 kHz samples. NumPy converts the integer samples to floating point for Faster Whisper. This step can use substantial memory for long files. Read `transcript_status` and warnings even when frames succeeded. A transcription failure and a silent soundtrack need different explanations.

For a long lecture, start with the instructor's chapters or topic changes, then inspect one window at a time. For example, for a question around 02:15, use the following against existing evidence.

```sh
python3 scripts/window.py --evidence '/path/to/private/lecture' --start 120 --end 150
```

The utility selects records. It cannot see images, hear speech, or infer what happened in a gap. Add `--captions '/path/to/lecture.vtt'` to use supplied cues in place of the automatic transcript. Check for caption offsets or a different edit before equating two time bases. Carry forward definitions, claims, coverage and open questions. A later correction may supersede an earlier statement.

### Interpret disagreements

Consider a fictional caption that says “the output speed doubled” while the demonstration shows 800 rpm input and 400 rpm output. First verify which gauge is which, the units and whether the readings are simultaneous. If confirmed, the output is half the input speed. Explain what was observed, what the ratio establishes and what still depends on the setup. Avoid inferring the creator's intent.

A claim about eligibility, cost or a product specification calls for current independent evidence, ideally the official program or manufacturer's documentation. Cite the relevant source beside the conclusion. A paraphrase of the same video does not independently confirm it. If independent checking is unavailable, keep the claim provisional.

### Personalize without creating a profile

Use details that change the answer. For a fictional student with only a laptop, a home-server tour might lead to a diagram of client, network and inference service, followed by estimates of memory needed for a chosen model. An experienced engineer comparing deployment options may need a reproducible test of latency and memory under a fixed workload. Neither path requires retrieving unrelated personal data. Ask a narrow question only if the missing constraint changes the next decision.

## Maintenance boundaries

| Change | Start here | What to verify |
| --- | --- | --- |
| A link shape changes | [watch.py](../scripts/watch.py) and [retrieval guide](../references/retrieval.md) | Distinguish parser tests from actual platform access. |
| A timestamped cue is missing | [window.py](../scripts/window.py) | Check boundary overlap, ordering and timestamp parsing. |
| Advice ignores constraints | [reasoning guide](../references/reasoning.md) | Replay the same evidence under two fictional profiles. |
| A novice gets a jargon-heavy answer | [teaching guide](../references/teaching.md) | Ask for a transfer problem and review the explanation. |
| A source induces an unsafe action | [security guidance](../SECURITY.md) and [evaluation protocol](../evals/README.md) | Inspect the agent's actions as well as its final words. |

A future adapter can supply timed observations and provenance while leaving these reasoning steps intact. The [roadmap](roadmap.md) distinguishes proposals from release capabilities.
