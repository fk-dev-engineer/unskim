# Platform and media checks

**Unskim 2.0.0 release candidate · 29 December 2026 UTC**

## Public web reader

A live check here means a request to the host's web reader during validation. The reader can return indexed or cached material. This did not establish live playback, global availability or the current privacy setting of any post. These checks used public links without signing in, spending credits or downloading platform media.

| Source and provenance | Direct reader result | Evidence available for answering |
| --- | --- | --- |
| [Instagram Reel 1](https://www.instagram.com/reel/C146-R_q3Ic/) and [Reel 2](https://www.instagram.com/reel/Cz_0NzkKkvG/) from [Harvard's event listing](https://cmestunisia.fas.harvard.edu/event/baha-lajmi-drawmyscience-pop-science-tunisian-arabic) | Each URL returned an inaccessible result. | The event page describes the topics. No Reel footage, timed captions or audio came through. |
| [Instagram Reel 3](https://www.instagram.com/reel/C3s6x87xY-R/) from the [University of Utah's STEM resources](https://stemap.utah.edu/resources/prospective-students.php) | Inaccessible in this tool. | A public reference to the URL only. |
| [YouTube Short on a drone project](https://www.youtube.com/shorts/vwzGQbo8884) from [Illinois Aerospace Engineering](https://aerospace.illinois.edu/news/72757) | The reader returned a matching title and a page footer. | The university describes an LED drone and composited frames. Its account cannot confirm the actual flight path shown. |
| [Long-form MIT lecture](https://www.youtube.com/watch?v=YiqIkSHSmyc) | Direct URL inaccessible to the reader. Search returned a title and description. | [MIT OpenCourseWare](https://ocw.mit.edu/courses/18-065-matrix-methods-in-data-analysis-signal-processing-and-machine-learning-spring-2018/resources/lecture-1-the-column-space-of-a-contains-all-vectors-ax/) supplied an outline and problems. No lecture footage, speech or timing was established by the reader. |

All three Instagram attempts used links published on public institutional pages. Their current playback status could not be inferred from those pages. [Instagram's oEmbed documentation](https://developers.facebook.com/docs/instagram-platform/oembed/) limits its API to display use, so the project does not use it to extract evidence.

## Browser follow-up

The lead reviewer had an in-app browser and repeated three of the checks in the ordinary player. This is **partial visual access**. No platform audio was evaluated.

| Target | What the reviewer inspected | Limit |
| --- | --- | --- |
| [Instagram Reel 1](https://www.instagram.com/reel/C146-R_q3Ic/) | Signed out, the reviewer dismissed an optional sign-up prompt and saw changing footage. Three visual samples included bilingual captions, a presenter opening a refrigerator and a caption referring to freezing rats. | Muted, without sample timecodes. A caption alone does not verify an event. No browser result for Reels 2 or 3. |
| [Drone Short](https://www.youtube.com/shorts/vwzGQbo8884) | After selecting Play, two samples showed a point of light changing position below and a changing blue trace above. | These samples cannot establish a complete trajectory or how it was generated. |
| [MIT lecture](https://www.youtube.com/watch?v=YiqIkSHSmyc) | The player showed a duration of 52:14. The title card was visible at 0 and 2 seconds. A host transcript export to private text succeeded. | No complete visual review. Export success does not establish transcript accuracy. No transcript is distributed. |

The reader and player results differ because the tools expose different evidence. No downloader, credentials or access-control workaround was used.

## Reel interpretation on replay

During closeout the reviewer opened Reel 1 again and dismissed the optional prompt using its close control. Three new samples showed an appliance-interior view, a presenter in green scrubs and bilingual captions introducing a question about why scientists would warm hamsters in microwaves. The pictures and captions together support an interpretation of the opening as a staged setup for a historical science question. The reviewer left the player muted. No visual timecodes or full timeline were available from the samples. The [release report](testing.md#targeted-behavioral-checks) describes the limits of the manual skill run.

## Synthetic and local checks

- **Native connector, synthetic payload.** A readiness check returned a ready status. The connector's own mock-media test delivered two images, a white 1 on red followed by a white 2 on blue, and a short audio sample with two distinct tones. This checks multimodal transport only. It exercises neither a real upload nor a social platform.
- **Real local extraction, synthetic content.** On macOS with Python 3.9.6 and FFmpeg 9.1, the [six-second demo](../examples/README.md) produced two samples at requested times 0 and 3 seconds. Direct JPEG inspection showed two rows of three gold squares, then three rows of two blue squares. A separate detail run over [2, 4) with the default half-second interval produced four records. The clip has no audio. A separate one-second generated WebM yielded one sample. With an intentionally missing model directory on an MP4 containing an audio track, the utility retained visual evidence and recorded the failed transcription.
- **Boundaries.** No inference about arbitrary Instagram posts, TikTok playback, arbitrary direct media URLs or universal platform support follows from these observations. The standalone utility validates selected URL shapes offline. Browser access, transcript availability and permission to share a file are separate conditions.

## Repeating an access check

1. Open the public target in the host web reader if available. Record the date, tool and text actually returned.
2. Where permitted, open the same URL in the host browser and confirm the selected item. Dismiss only an optional prompt with a visible close control. Stop at access restrictions. If Play is offered, inspect the player at distinct moments. Note visible times and mute state. Keep titles, poster images, observed action and heard audio separate.
3. If exposed by the host, use its authorized transcript export to a private destination or inspect [Show transcript](https://support.google.com/youtube/answer/15930243?hl=en). Check alignment before attributing captions to a visual event. Avoid publishing raw transcripts or account screenshots.
4. Record the reviewed interval and any gates. Results can change with indexing, region, host tools, availability or privacy settings. Keep private URLs and credentials out of reports.

See the [retrieval workflow](../references/retrieval.md) for runtime choices and the [testing report](testing.md) for release-wide findings.
