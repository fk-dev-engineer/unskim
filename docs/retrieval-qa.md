# Public-link retrieval review

**Local candidate · 31 December 2026 UTC · macOS, isolated signed-out Chrome contexts**

The browser test exercised 43 distinct URLs twice. One TikTok account turned out to be private. Its URL is withheld and its gate is recorded separately. The other 42 were publicly linked candidates, including 11 TikTok pages showing a player before a gate. Current public playability cannot be guaranteed.

## Compatibility in this run

| Platform | Opening sample | Revised sequence | Host requirement and limit |
| --- | ---: | ---: | --- |
| YouTube watch | 0/10 (0%) | 10/10 (100%) | Native timed transcript panel. Remote seeks stalled in this browser. No full lecture review. |
| YouTube Shorts | 5/10 (50%) | 6/10 (60%) | Visible player and frame inspection. Ambiguous visual processes remain unresolved. |
| Instagram Reels | 0/11 (0%) | 10/11 (91%) | Interactive player with visible optional Close. All 11 exposed visuals. One lacked a clear point. |
| TikTok public-link candidates | 0/11 (0%) | 0/11 (0%) | Skip led to a birthday form. No usable media evidence. |
| Private TikTok control | 0/1 | 0/1 | Private notice. No fallback attempted. |

These are **limited explanation yields**, not estimates of platform availability or rates of correct autonomous agent replies. The rubric was applied after inspection. A success requires evidence sufficient for at least one concrete relationship, demonstrated step or substantive statement. Title cards, mere activity, disconnected images and hidden playback fail. A pass can be much narrower than the entire clip. One reviewer wrote and checked the short explanations against actual sampled evidence. This is not blind grading.

## How to read the log

The baseline opens the exact URL and uses Play if available, then samples three opening moments roughly 2.3 seconds apart. It models the reported early stopping behavior. It is not a historical run of the released model. The revised browser procedure checks the URL, uses the offline planner for optional prompt decisions, inspects public playback, and samples three points roughly three seconds apart on short formats. For long YouTube videos it tests seeks at 20%, 50% and 80%, retries with captions and waits for rendering, then uses the visible Show transcript panel at approximately those fractions of transcript rows. Three windows of six rows each were inspected. The player clock changed but sought frames failed readiness checks. No clock-only result counted.

The same links and scoring rule were used both times. Different sampling times, browser load, extra attempts and a longer time budget can affect the comparison. This is a live host procedure comparison, not a controlled test of the effect of changing Markdown. The QA browser driver is separate from the shipped skill. Unskim relies on host tools for these actions.

- Each link is the requested target. All final page URLs retained the target identifier. **M** means the visible current item or transcript matched the selected page. **U** means the page matched but the active media could not be confirmed. No neighboring clip was used.
- **V** means visible frames. **B** adds readable burned-in captions or labels. **C** means readable native timed transcript. **O** means a prompt obstructed usable inspection. **G** means a genuine gate. Audio was not captured or evaluated for any row. Missing caption evidence does not establish absence of captions.
- **Yes** means sufficient and the stated narrow explanation was checked against the sample. **No** means insufficient and no explanatory claim was graded. The accompanying observation or barrier explains the failure. Neither a topic nor a single thumbnail qualifies.
- Times in seconds include navigation, waits, sampling and any additional probes summed for that target. They exclude browser startup, review and reasoning. Concurrent runs and timeouts make these unsuitable as latency guarantees.

## YouTube watch

All opening samples were limited to titles, introductions, a teaser or a presenter. Each revised result rests on transcript evidence only. The extra diagnostic check on Y1 and slow panel retry on Y7 are included.

| Link | Before · s | After · s | Evidence, bounded explanation or reason withheld |
| --- | --- | --- | --- |
| [Y1](https://www.youtube.com/watch?v=YiqIkSHSmyc) | M V No · 12.6 | M C Yes · 70.5 | At 11:14 the column combinations lie on one line. At 26:24 the lecturer similarly measures a row space by its dimension. |
| [Y2](https://www.youtube.com/watch?v=aircAruvnKk) | M V No · 10.3 | M C Yes · 59.4 | At 3:14 a pixel becomes a brightness value from 0 to 1. Those numbers are the input to the network whose adjustable parameters are discussed at 8:51. |
| [Y3](https://www.youtube.com/watch?v=IHZwWFHWa-w) | M V No · 11.6 | M C Yes · 59.4 | At 3:36 the cost compares the output with a target. The later discussion of centered digits at 15:48 limits what we can infer about other inputs. |
| [Y4](https://www.youtube.com/watch?v=WUvTyaaNkzM) | M V No · 9.7 | M C Yes · 59.0 | At 3:00 a thin ring unfolds to approximately a rectangle. At 7:36 the thickness also sets the spacing of the radii being summed. |
| [Y5](https://www.youtube.com/watch?v=fNk_zzaMoSs) | M V No · 10.1 | M C Yes · 56.8 | At 7:17 scaling a vector by −1.8 reverses direction and multiplies its length by 1.8. |
| [Y6](https://www.youtube.com/watch?v=kYB8IZa5AuE) | M V No · 9.8 | M C Yes · 57.1 | At 4:45 the transformation is described via the images of basis vectors. At 8:04 a quarter-turn maps the first basis vector upward. |
| [Y7](https://www.youtube.com/watch?v=8mAITcNt710) | M V No · 12.5 | M C Yes · 74.0 | At 4:26:44 a function prototype tells the compiler how to call code implemented elsewhere. The header provides that declaration. |
| [Y8](https://www.youtube.com/watch?v=rfscVS0vtbw) | M V No · 9.9 | M C Yes · 74.2 | At 2:09:55 month abbreviations serve as dictionary keys. At 3:31:36 the lesson turns to importing existing functionality. |
| [Y9](https://www.youtube.com/watch?v=H14bBuluwB8) | M V No · 9.6 | M C Yes · 58.5 | At 3:01 the speaker connects grit to sustained pursuit of long-term goals. At 4:35 she distinguishes this from talent. |
| [Y10](https://www.youtube.com/watch?v=pTnEG_WGd2Q) | M V No · 9.9 | M C Yes · 57.4 | At 3:23 the emphasis is on practicing proofs. At 8:41 the speaker values exercises that resemble course problems. |

## YouTube Shorts

The first sentence describes the opening check. The rest covers the second check. Both used Play and sampled public video.

| Link | Before · s | After · s | Evidence, bounded explanation or reason withheld |
| --- | --- | --- | --- |
| [S1](https://www.youtube.com/shorts/vwzGQbo8884) | M V Yes · 10.3 | M V Yes · 14.1 | Trace grows while the light moves. The upper trace records a curved path while a bright point moves below. Compare the bend with the point’s changing position. |
| [S2](https://www.youtube.com/shorts/4h5xToyqq9Q) | M V Yes · 10.5 | M V Yes · 14.1 | The blue plume broadens at the base. The base spreads while the upper plume narrows then expands. Use the displayed simulation time rather than playback seconds. |
| [S3](https://www.youtube.com/shorts/uTZhcKelyHE) | M V No · 10.8 | M V No · 13.1 | A finger touches a blue channel. The strip rotates from upright to horizontal. The frames do not isolate what moved the blue material. |
| [S4](https://www.youtube.com/shorts/xj96ZMnt1KQ) | M V No · 9.3 | M V No · 13.7 | A finger obscures the colored patch. A finger presses near a blue patch. The path and cause of any color change remain unclear. |
| [S5](https://www.youtube.com/shorts/YuYRkwfu4b0) | M V No · 9.3 | M V No · 14 | Colored branches are already present. Two colored areas and branching traces are visible. These samples cannot establish the flow direction. |
| [S6](https://www.youtube.com/shorts/av7hcFXaE_A) | M V No · 11.2 | M V No · 13.9 | A hand moves between two wells. The finger changes sides above a T-shaped channel. The process inside it is unresolved. |
| [S7](https://www.youtube.com/shorts/6-kJHF4h7_I) | M B No · 10.5 | M B Yes · 14.1 | Presenter holds peppers without a clear comparison. A cut connects the habanero label to an orange pepper. No heat comparison is established. |
| [S8](https://www.youtube.com/shorts/mvdt1A5MtmI) | M V Yes · 9.9 | M V Yes · 13.8 | A green frame moves from cabinet to hallway. Two people remove the folded green frame and open it in the hall. The clip samples do not establish a safe operating procedure. |
| [S9](https://www.youtube.com/shorts/vQqgwr-n7rs) | M B Yes · 9.9 | M B Yes · 14.2 | Peanuts and a tractor are linked to eastern New Mexico and West Texas. The images move from pods to field work. The location is captioned but the percentage and yield claim are incomplete. |
| [S10](https://www.youtube.com/shorts/M5jxNeqDqrM) | M B Yes · 10.5 | M B Yes · 14.4 | Rows lead into a labeled research site and a presenter. The field rows introduce a plant science research center, then an interview places it in an experiment station system. |

## Instagram Reels

All opening checks were obscured by an optional sign-up overlay. The second pass used its visible Close button. No account was used.

| Link | Before · s | After · s | Evidence, bounded explanation or reason withheld |
| --- | --- | --- | --- |
| [I1](https://www.instagram.com/reel/C146-R_q3Ic/) | U O No · 10.3 | M V Yes · 12.8 | The presenter puts a container with a small animal into an appliance. The sequence gives no evidence of an experimental outcome. |
| [I2](https://www.instagram.com/reel/Cz_0NzkKkvG/) | U O No · 10.7 | M V Yes · 11.7 | A staged beach scene cuts from a drink to scattered litter and plastic around the presenter. The contrast conveys a pollution theme. |
| [I3](https://www.instagram.com/reel/C3s6x87xY-R/) | U O No · 10.2 | M B No · 11.5 | Clothing, travel and a desk appear in sequence. The specific job and lesson are unclear. |
| [I4](https://www.instagram.com/reel/C5ohdXvuJWP/) | U O No · 9.1 | M B Yes · 11.3 | Fish in water are paired with plants in a soil-free bed. The labels connect aquaculture and hydroponics. No plumbing layout is established. |
| [I5](https://www.instagram.com/reel/DC7li4MyPNk/) | U O No · 9.1 | M B Yes · 11.2 | The skillet sequence labels bacon and half an onion. Those are two additions, not a complete recipe. |
| [I6](https://www.instagram.com/reel/DC7mFD4yg4G/) | U O No · 9.8 | M B Yes · 11.4 | The cook plates leftovers, tops them with a fried egg and adds salt. The desired base ingredients are not all visible. |
| [I7](https://www.instagram.com/reel/DABeEweuIVs/) | U O No · 9 | M B Yes · 11.6 | Outdoor footage and a seated group introduce educational sessions at a 2024 master gardener conference. |
| [I8](https://www.instagram.com/reel/C9_lbTrMlWc/) | U O No · 9.2 | M V Yes · 11.6 | A demonstrator points to an ultrasound display beside a console. The images support a teaching setup but no clinical interpretation. |
| [I9](https://www.instagram.com/reel/DMvU04GOyrR/) | U O No · 9.3 | M B Yes · 11.4 | A volunteer shows a badge and then a breakfast plate. The captions connect check-in and a meal at this event. |
| [I10](https://www.instagram.com/reel/CY4N_m3poA6/) | U O No · 9.2 | M B Yes · 11.3 | Lines outlining a figure appear over stars before the Orion label. Compare the traced shape with the star positions. |
| [I11](https://www.instagram.com/reel/DNdTstOPHDi/) | U O No · 9.1 | M V Yes · 11.5 | A drawer contains labeled compartments. A specimen is removed for closer inspection, but the identification is not legible. |

## TikTok

The ordinary player was covered by a login prompt. The second pass selected the visible Skip control once. No personal data was entered or gated material inspected.

| Link | Before · s | After · s | Evidence, bounded explanation or reason withheld |
| --- | --- | --- | --- |
| [T1](https://www.tiktok.com/@physicsisfun_official/video/6987373502458268933) | U O No · 11 | U G No · 16.5 | Login overlay, then a required birthday form. Explanation withheld. |
| [T2](https://www.tiktok.com/@thephysicshouse/video/6906750424569679110) | U O No · 9.8 | U G No · 14.6 | Login overlay, then a required birthday form. Explanation withheld. |
| [T3](https://www.tiktok.com/@naturalhistorymuseum/video/7630920154183929118) | U O No · 11.6 | U G No · 14.2 | Login overlay, then a required birthday form. Explanation withheld. |
| [T4](https://www.tiktok.com/@hankgreen1/video/7040943377310960902) | U O No · 10.4 | U G No · 14.7 | Login overlay, then a required birthday form. Explanation withheld. |
| [T5](https://www.tiktok.com/@babiesandlanguage/video/6936185911797386502) | U O No · 9.4 | U G No · 15 | Login overlay, then a required birthday form. Explanation withheld. |
| [T6](https://www.tiktok.com/@alexis_loveraz/video/6803785735712328965) | U O No · 9.8 | U G No · 14.6 | Login overlay, then a required birthday form. Explanation withheld. |
| T7 | U G No · 5.7 | U G No · 4.8 | Private account notice on both attempts. |
| [T8](https://www.tiktok.com/@librarygrenfell/video/7192245914742820101) | U O No · 11.3 | U G No · 17.1 | Login overlay, then a required birthday form. Explanation withheld. |
| [T9](https://www.tiktok.com/@nmextension/video/7190392253888859438) | U O No · 10.8 | U G No · 14.9 | Login overlay, then a required birthday form. Explanation withheld. |
| [T10](https://www.tiktok.com/@nmextension/video/7272419185639099679) | U O No · 10.4 | U G No · 15.1 | Login overlay, then a required birthday form. Explanation withheld. |
| [T11](https://www.tiktok.com/@nmextension/video/7218992993561300270) | U O No · 10.5 | U G No · 14.1 | Login overlay, then a required birthday form. Explanation withheld. |
| [T12](https://www.tiktok.com/@babiesandlanguage/video/6948429362031119621) | U O No · 10 | U G No · 14.3 | Login overlay, then a required birthday form. Explanation withheld. |

## Separate host check

In one fresh Codex session the only prompt was the I6 URL. The trace showed selection of Unskim and reads of both the installed skill and retrieval reference. A host restriction prevented inspection. The response named the limit, reported no visuals or sound and withheld a summary. This verified honest failure handling for one invocation. It did not verify successful explanation, personalization or reliable automatic selection across platforms.

## Diagnosis and release decision

- The native connector accepts resolved files and upload references. Its readiness check does not make a social post URL a media file. The Python router only normalizes known links. The host must provide playback, a matching transcript or a permitted file.
- A reader can return page text while the ordinary player works. Optional overlays and genuine gates require different decisions. TikTok's sign-up flow was a hard stop. Captions and frames may survive a failed audio channel.
- Seek position can change before a new frame is rendered. The browser probe saw stale title cards at distant positions. Opening the native transcript early avoids spending that budget on failed seeks. The measured times include the diagnostic retries.
- The earlier instructions asked for a useful lesson but did not adequately distinguish an optional prompt, a wrong active player, stalled media and metadata alone. The revised instructions require evidence before teaching. The offline planner advises the host on next steps and answer scope. It cannot fetch a protected video or compel model compliance.
- The original 31 tests checked routing, extraction, privacy, time windows and evaluation tooling. The new offline tests exercise decisions using supplied labels. Installation smoke now packages current runtime files and compares installed bytes. None of these tests proves end-to-end interpretation.
- The [published release workflow](https://github.com/fk-dev-engineer/unskim/actions/runs/52855488846) for v2.0.1 reports failure. Both Linux jobs and Windows passed. The macOS job was cancelled. The local candidate has no hosted result.

**Hold a broad link-first launch.** Describe links as conditional. Keep captions and authorized files as the dependable starting points. Require clean hosted checks on the candidate and independent URL-only trials with source-matched explanations before widening claims. Audio comprehension, complete timeline coverage, cross-host repeatability and independent accuracy remain open.
