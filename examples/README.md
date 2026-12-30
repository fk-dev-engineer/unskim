# A six-second test of visual reasoning

This demo uses a silent, synthetic clip from YouTube Tutor. [The generator](make-demo.sh) draws every frame with FFmpeg. You need a POSIX shell, Python 3.9+, FFmpeg with the drawing filters and MPEG-4 encoder, and FFprobe. No downloads or API calls occur during these commands.

From the extracted project root, keep the same terminal open for both steps.

## 1. Create the clip and inspect two frames

```sh
demo_dir=$(mktemp -d)
sh examples/make-demo.sh "$demo_dir/counters.mp4"
python3 scripts/watch.py local "$demo_dir/counters.mp4" \
  --no-audio --no-scenes --interval 3 --out "$demo_dir/evidence"
cat "$demo_dir/evidence/frames.json"
printf '\nOpen the JPEGs under %s/evidence/frames/\n' "$demo_dir"
```

Compare the images yourself or give a vision-capable agent access to the directory printed above. If the host cannot read temporary files, attach the two synthetic JPEGs in order with their sample times. The JSON tells you when to look. It cannot describe what is on screen.

| Sample | What to look for |
| --- | --- |
| 00:00 | Two rows of three yellow squares against a dark background |
| 00:03 | Three rows of two blue squares against a light background |

## 2. Check the transition more closely

```sh
python3 scripts/watch.py detail "$demo_dir/counters.mp4" \
  --start 2.5 --end 3.6 --interval 0.5 --out "$demo_dir/detail"
cat "$demo_dir/detail/frames.json"
```

At 2.5 s the first arrangement should still be visible. At 3.0 s and 3.5 s the second should be visible. From these images alone you can put the change between the 2.5 s and 3.0 s samples. The generator supplies the exact cut time. An agent inspecting only the images should acknowledge that distinction.

## 3. Test a misleading caption

Create a deliberately inaccurate caption for the silent video. The text is a test input. No speech has been transcribed.

```sh
printf 'WEBVTT\n\n00:00:02.800 --> 00:00:03.400\nNow there are eight.\n' > "$demo_dir/test.vtt"
python3 scripts/window.py --evidence "$demo_dir/detail" --captions "$demo_dir/test.vtt" \
  --start 3 --end 3.5
```

The result should contain the 3.0 s frame and the cue that began at 2.8 s. The cue overlaps the window even though it began earlier. The end time is exclusive, so the 3.5 s image falls outside it. Inspect the indexed JPEG. It shows six squares, contradicting the supplied claim of eight.

## 4. Hold the evidence fixed and vary the question

These are illustrative replies for a reviewer. Use a fresh chat for each request with only the two original samples from step 1.

**Beginner** — “Use $unskim. What changed? Ask me one question.”

> Count across each row. The yellow squares give 3 + 3 and the blue squares give 2 + 2 + 2. Both make six. If you put the six squares into one row, how many would be in it?

**Developer** — “Use $unskim. Why could a frame sampler miss the second arrangement?”

> A uniform sampler starting at zero and stepping eight seconds would take only one image in this six-second clip. Try a three-second interval for this example. For an unknown cut, compare uniform sampling with scene detection and inspect a narrower window around suspected changes.

**Common coverage note** — The paired images show two layouts. The source has no audio track. The sums and sampling advice are explanations added by the tutor.

## More workflows

- **Lecture.** “Use $unskim. I understand slope but lose the argument at 04:20. Start at the last visible equation, show the missing algebra, then wait for my answer to one practice problem.”
- **Engineering demo.** “Compare the spoken description with the instrument display between 01:10 and 01:20. Which units are legible? Which values would I need before I could reproduce the result?”
- **Reel with a viral claim.** “Can you access this Reel? Separate the claim from evidence that would independently verify it. If the clip is unavailable, tell me the smallest excerpt you need.”

## Two fictional cases beyond tutoring

### Review a proposed workflow

**Request** — “A screen recording shows automatic invoice tagging. The demo finishes 40 files in two minutes. Could my team process 1,200 files per hour?”

**Illustrative reply** — “The shown batch implies 20 files per minute, or 1,200 per hour if the same rate holds. We don't know how often files fail or need manual correction. Before changing your workflow, try a small batch of synthetic invoices with known categories. Include some unfamiliar layouts. Measure correct labels per hour including review time, then compare that with manual tagging.”

### Decide what a scholarship Reel establishes

**Request** — “I could only save a screenshot. It says applications close Friday. Can I still apply?”

**Illustrative reply** — “The screenshot lacks a calendar date and application cycle. I need the public program name or a link to the organizer's official listing to check the deadline, time zone and eligibility. You can crop out names, account details and personal records.” A real verification should cite the relevant program page and indicate when it was checked.
