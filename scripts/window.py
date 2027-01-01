#!/usr/bin/env python3
"""Select local evidence in [start, end) without opening media or calling a service."""
import argparse
import json
import math
import re
import sys
from pathlib import Path

STAMP = r"(?:(?:[0-9]+):)?[0-5]?[0-9]:[0-5][0-9](?:[.,][0-9]{1,3})?"
RANGE = re.compile(rf"({STAMP})\s+-->\s+({STAMP})(?:[ \t]+.*)?")
POINT = re.compile(rf"\[([0-9]+:[0-5][0-9]|{STAMP})\][ \t]+(.+)")


def read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Expected a regular local file.")
    with path.open("rb") as stream:
        data = stream.read(8_000_001)
    if len(data) > 8_000_000:
        raise ValueError("Split files larger than 8 MB into shorter excerpts.")
    return data.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")


def valid(t):
    return type(t) in (float, int) and math.isfinite(t) and t >= 0


def seconds(stamp):
    total = 0
    for part in stamp.replace(",", ".").split(":"):
        total = total * 60 + float(part)
    if not valid(total):
        raise ValueError("Invalid timestamp.")
    return total


def captions(path):
    text = read(path).strip()
    if path.suffix.lower() == ".txt":
        for line in text.splitlines():
            line = line.strip()
            if not line or line == "YouTube transcript" or line.startswith(("Video ID:", "Language:", "Captions:")):
                continue
            match = POINT.fullmatch(line)
            if not match:
                raise ValueError("Expected one [m:ss] text line per point.")
            yield {"start": seconds(match[1]), "end": None, "text": match[2]}
        return
    if path.suffix.lower() not in (".vtt", ".srt"):
        raise ValueError("Use SRT, WebVTT or bracket-timed TXT.")
    for block in re.split(r"\n[ \t]*\n+", text):
        lines = block.strip().splitlines()
        if not lines:
            continue
        if lines[0].split()[0] in {"WEBVTT", "NOTE", "STYLE", "REGION"}:
            if "-->" in block:
                raise ValueError("Separate caption metadata and cues with blank lines.")
            continue
        if "-->" not in lines[0]:
            lines.pop(0)  # Optional cue identifier
        match = RANGE.fullmatch(lines.pop(0).strip()) if lines else None
        if not match or not lines or any("-->" in line for line in lines):
            raise ValueError("Malformed caption block. Check timing and blank lines.")
        yield {"start": seconds(match[1]), "end": seconds(match[2]), "text": "\n".join(lines)}


def select(evidence, source, start, end):
    if not valid(start) or not valid(end) or start >= end:
        raise ValueError("Expected finite seconds with 0 <= start < end.")
    frames, rows, kind = [], [], "none"
    if evidence:
        index = json.loads(read(evidence / "frames.json"))
        if not isinstance(index, list):
            raise ValueError("Expected a list of samples.")
        for sample in index:
            t, name = sample["seconds"], sample["file"]
            if not valid(t) or not re.fullmatch(r"frames/[0-9]+\.jpg", name):
                raise ValueError("Invalid frame record.")
            if start <= t < end:
                frames.append({"seconds": t, "file": name})
        transcript = evidence / "transcript.json"
        if not source and transcript.exists():
            rows = json.loads(read(transcript))
            kind = "local_transcript"
            manifest = evidence / "manifest.json"
            if manifest.exists():
                descriptor = json.loads(read(manifest))
                if descriptor.get("schema") == 1 and descriptor.get("text_source") == "aligned_captions":
                    kind = "aligned_captions"
            if not isinstance(rows, list):
                raise ValueError("Expected a list of speech segments.")
    if source:
        rows, kind = list(captions(source)), "supplied_captions"
        if not rows:
            raise ValueError("No caption cues found.")
    cues = []
    for row in rows:
        a, b, text = row["start"], row["end"], row["text"]
        point = b is None and (kind == "aligned_captions" or
                               (source and source.suffix.lower() == ".txt"))
        if (not valid(a) or not isinstance(text, str) or not text.strip()
                or (not point and (not valid(b) or b <= a))):
            raise ValueError("Invalid speech segment.")
        if a < end and (a >= start if point else b > start):
            cues.append({"start": a, "end": b, "text": text})
    return {"window_seconds": [start, end], "text_source": kind,
            "frames": sorted(frames, key=lambda x: x["seconds"]),
            "cues": sorted(cues, key=lambda x: x["start"]),
            "status": "indexed_only" if frames or cues else "no_matching_records"}


class WindowParser(argparse.ArgumentParser):
    def error(self, message):
        # argparse includes raw argument values in some errors.
        self.print_usage(sys.stderr)
        self.exit(2, "Invalid arguments. Use --help for syntax.\n")


def main():
    parser = WindowParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--evidence", type=Path, help="Trusted watch.py output directory")
    parser.add_argument("--captions", type=Path, help="Local SRT, VTT or bracket-timed TXT")
    parser.add_argument("--start", type=float, required=True)
    parser.add_argument("--end", type=float, required=True)
    args = parser.parse_args()
    if not (args.evidence or args.captions):
        parser.exit(2, "Supply --evidence, --captions or both.\n")
    try:
        data = select(args.evidence, args.captions, args.start, args.end)
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError,
            IndexError, OverflowError, RecursionError):
        parser.exit(2, "Check local paths, UTF-8 encoding and evidence format.\n")
    except ValueError as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(data, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
