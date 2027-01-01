# Acquisition validation for the local candidate

| Path | Observable result |
| --- | --- |
| Direct media, fresh Codex session | `$unskim` with the public MDN CC0 flower MP4 invoked the installed acquisition command. The agent opened seven rendered frames and identified the petals opening around 0:03. The run used an authorized network connection and FFmpeg. It made no audio claim. |
| Local media and speech, fresh Codex session | The installed acquisition command decoded an 11-second local fixture and ran the existing offline English speech model. The answer identified the red-to-blue change around 0:03 and read the recovered speech from the generated cues. A direct pipeline run produced 15 frames and two speech segments. |
| YouTube host handoff, fresh Codex session | The installed script imported three timed transcript cues saved by an earlier authorized browser inspection. The agent queried an index window around 11:14 and explained the cue's limited meaning. The session reused these artifacts without opening YouTube. |
| Scene and overview sampling | The deterministic suite decodes a real synthetic two-color cut and asserts a cut sample under the frame budget. A separate 190-second local fixture exercised bounded, distributed overview sampling. |
| Official account-backed APIs | Response handling, source matching, caption parsing and separation of API credentials from media transfers were tested with mocked responses. Live OAuth and API access were not exercised. |
| Instagram and TikTok player receipts | The format and fail-closed access rules have deterministic coverage. No new successful autonomous live acquisition was established on either platform. See the [earlier browser benchmark](retrieval-qa.md) for observed limits. |

The new work adds acquisition for authorized direct HTTPS files and official API responses, an explicit host handoff, and structured extraction with adaptive sampling. The original FFmpeg and offline speech components still perform decoding and recognition. The scripts rely on the host for native tool invocation and authorized public social playback. Access gates and host permissions apply to every path.

Installation smoke tests the working-tree candidate on the development Mac. Windows installer changes await native CI. The current public release predates this work.

## TikTok official Embed Player follow-up

The browser adapter verified ordinary playback on a separate public [marine-center clip](https://www.tiktok.com/@paige.horton/video/7151153479774440750) before opening TikTok's official embed. The Play button enabled playback after a message-only attempt left the embed at its cover. The iframe reported readiness, playing state and current time; a documented seek advanced playback to the new position in the prototype. The installed adapter exported three JPEGs at approximately 1.1, 2.9 and 4.8 seconds, and the Python acquisition pipeline indexed them. The opening frames show a yellow Hawaii Undersea Research Lab vehicle under a marine-center title and then cut to the presenter. The samples cover the introduction only. Audio was muted and the run did not export a subtitle stream. Two other candidate posts encountered sign-in or birthday requirements during ordinary playback and were excluded before embedding.

A fresh URL-only Codex run using the optional adapter stopped when its command environment could not launch Chrome. A separate fresh run imported the already captured receipt and opened all three JPEGs. In another URL-only run, the ordinary browser tool inspected opening frames before TikTok displayed a birthday requirement, then stopped. These runs verify limited visual interpretation and host-to-skill transfer. Live URL-to-iframe-to-answer execution in the restricted Codex command environment remains blocked at Chrome launch.
