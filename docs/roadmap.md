# Development priorities

These are proposals. None of the work below is a dependency for 2.0.0.

| Priority | Next experiment | Evidence needed to proceed |
| --- | --- | --- |
| 1 · Repeatability | Re-run the [platform checks](platform-tests.md) from additional authorized hosts and the [offline suite](testing.md) across Python and operating system versions. | A dated matrix of access levels, dependency versions, failures and skipped checks. Reconsider a platform adapter only if authorized access adds usable evidence over host tools. |
| 2 · Quality | Compare blind responses across paired profiles, longer lectures, visual contradictions and rapid changes. Add original speech fixtures with reference transcripts. | Reviewer disagreement, observed timestamp errors, transcription errors and unsupported claims, reported separately by modality. |
| 3 · Efficiency | Measure peak memory and latency on long authorized recordings. Prototype chunked speech processing only if needed. | Lower peak memory with no missing boundary words on a held-out fixture. Preserve time offsets and bound disk use. |
| 4 · Model choice | Evaluate local reasoning, self-hosted transcription and vision-language adapters against the same evidence. | Demonstrable improvement in coverage, privacy or cost, with documented hardware needs and a working no-model fallback. |
| 5 · User-controlled knowledge | Explore consent-based learning history, semantic video search, personal knowledge bases and optional Obsidian delivery. | Explicit scope, retention, export, deletion and cross-user isolation tests before storing anything persistently. |
| 6 · Packaging | Consider a standalone app or homelab deployment if repeated workflows justify an independent service. | A measured need, a maintenance owner and a review of authentication, network isolation, resource limits and data handling. |

For near-term maintenance, prioritize failures that misstate what was observed or expose private data. An extra integration is useful only if it improves a real task under the user's access constraints.
