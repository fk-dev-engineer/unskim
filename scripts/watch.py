#!/usr/bin/env python3
"""Unskim 2.0.1 • Classify links offline or prepare evidence for a video assistant."""

import argparse
import importlib.util
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


YOUTUBE_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}
# Reject playlists and non-file protocols even for inputs disguised with a video suffix.
MEDIA_INPUT = ("-protocol_whitelist", "file", "-format_whitelist", "mov,matroska,wav,mp3")
MAX_FRAMES = 1000


class WatchError(RuntimeError):
    """Safe, actionable message for a failed operation."""


def run(*args, text=True):
    return subprocess.run(args, check=True, capture_output=True, text=text, timeout=180).stdout


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")


def route(value):
    """Only return reconstructed URLs. No DNS, redirects, or remote requests."""
    if (len(value) > 4096 or not value.isascii() or not value.isprintable()
            or " " in value or "\\" in value):
        raise ValueError("Expected an encoded HTTPS video URL.")
    try:
        url = urlsplit(value)
    except ValueError:
        raise ValueError("Malformed video URL.") from None
    if url.scheme != "https":
        raise ValueError("Use HTTPS.")
    host = url.netloc.lower()  # Reject userinfo, custom ports and lookalikes.
    if host in YOUTUBE_HOSTS:
        platform, kind = "youtube", "video"
        if host == "youtu.be":
            video_id = url.path[1:].removesuffix("/")
        elif url.path == "/watch":
            values = parse_qs(url.query, keep_blank_values=True).get("v", [])
            video_id = values[0] if len(values) == 1 else ""
        elif match := re.fullmatch(r"/(shorts|live)/([A-Za-z0-9_-]{11})/?", url.path):
            video_id = match[2]
            kind = "short" if match[1] == "shorts" else "live"
        else:
            video_id = ""
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
            raise ValueError("Invalid or ambiguous YouTube video ID.")
        canonical = "https://www.youtube.com/watch?v=" + video_id
    elif host in {"instagram.com", "www.instagram.com"}:
        match = re.fullmatch(
            r"/(?:[A-Za-z0-9_][A-Za-z0-9_.]{0,29}/)?(reels?|p)/([A-Za-z0-9_-]{5,32})/?",
            url.path,
        )
        if not match:
            raise ValueError("Expected an Instagram Reel or post URL.")
        platform = "instagram"
        kind = "post" if match[1] == "p" else "reel"
        prefix = "p" if kind == "post" else "reel"
        canonical = f"https://www.instagram.com/{prefix}/{match[2]}/"
    elif host in {"tiktok.com", "www.tiktok.com"}:
        match = re.fullmatch(r"/@([A-Za-z0-9_.]{1,32})/video/([0-9]{8,24})/?", url.path)
        if not match:
            raise ValueError("Expected a canonical TikTok video URL.")
        platform, kind = "tiktok", "video"
        canonical = f"https://www.tiktok.com/@{match[1]}/video/{match[2]}"
    else:
        raise ValueError("Unsupported host. Use a canonical platform link or authorized local file.")
    return {"platform": platform, "kind": kind, "url": canonical, "status": "classified_only"}


def doctor():
    print(json.dumps({
        "python": sys.version.split()[0],
        "ffmpeg": bool(shutil.which("ffmpeg")),
        "ffprobe": bool(shutil.which("ffprobe")),
        "faster_whisper": importlib.util.find_spec("faster_whisper") is not None,
    }, indent=2))


def probe(video):
    metadata = json.loads(run(
        "ffprobe", "-v", "error", *MEDIA_INPUT, "-show_entries",
        "format=duration:stream=codec_type:stream_disposition=attached_pic",
        "-of", "json", video,
    ))
    try:
        duration = float(metadata["format"]["duration"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("Media has no usable duration.") from None
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Media has no usable duration.")
    return duration, metadata.get("streams", [])


def frame(video, seconds, target):
    run(
        "ffmpeg", "-nostdin", "-v", "error", "-n", "-ss", f"{seconds:.3f}",
        *MEDIA_INPUT, "-i", video, "-map", "0:V:0", "-frames:v", "1",
        "-vf", "scale='min(1600,iw)':'min(1600,ih)':force_original_aspect_ratio=decrease",
        "-q:v", "2", "-update", "1", target,
    )
    return target.is_file() and target.stat().st_size > 0


def scene_times(video, start, end, times, budget, warnings):
    process = subprocess.run(
        [
            "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "info",
            "-ss", str(start), *MEDIA_INPUT, "-i", video, "-t", str(end - start),
            "-map", "0:V:0", "-an", "-vf", "scale=320:-2,select='gt(scene,0.28)',showinfo", "-f", "null", "-",
        ],
        capture_output=True, text=True, errors="replace", timeout=180,
    )
    if process.returncode:
        warnings.append("Scene-change detection failed; uniform sampling only.")
        return []
    pattern = r"pts_time:([0-9]+(?:\.[0-9]*)?(?:[eE][+-]?[0-9]+)?)"
    changes = [
        timestamp for value in re.findall(pattern, process.stderr)
        if start <= (timestamp := start + float(value)) < end
        and all(abs(timestamp - uniform) > 0.75 for uniform in times)
    ]
    if len(changes) > budget:
        changes = [changes[index * len(changes) // budget] for index in range(budget)]
    return changes


def transcribe(video, model_name):
    model_dir = Path(model_name).expanduser()
    # Without a tokenizer, faster-whisper may fall back to loading one online.
    if not all((model_dir / name).is_file() for name in ("model.bin", "tokenizer.json")):
        raise ValueError("Expected a complete local faster-whisper model.")

    from faster_whisper import WhisperModel
    import numpy as np

    model = WhisperModel(str(model_dir), device="cpu", compute_type="int8", local_files_only=True)
    # Decode under the same protocol policy as frame extraction and pass samples directly.
    pcm = run(
        "ffmpeg", "-nostdin", "-v", "error", *MEDIA_INPUT, "-i", video,
        "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-f", "s16le", "pipe:1", text=False,
    )
    samples = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768.0
    segments, info = model.transcribe(samples, vad_filter=False)
    rows = [
        {"start": segment.start, "end": segment.end, "text": segment.text.strip()}
        for segment in segments if segment.text.strip()
    ]
    return rows, info.language


def local(args):
    detail = args.mode == "detail"
    if not math.isfinite(args.interval) or args.interval <= 0 or not 1 <= args.max_frames <= MAX_FRAMES:
        raise ValueError("Use a finite positive interval and 1 to 1000 frames.")
    if detail and not (
        math.isfinite(args.start) and math.isfinite(args.end) and 0 <= args.start < args.end
    ):
        raise ValueError("Expected a finite interval with 0 <= start < end.")
    if not all(shutil.which(tool) for tool in ("ffmpeg", "ffprobe")):
        raise WatchError("Local extraction requires ffmpeg and ffprobe on PATH.")
    video = Path(args.video).expanduser().resolve(strict=True)
    if not video.is_file():
        raise ValueError("Expected a local media file.")
    duration, streams = probe(video)
    start = args.start if detail else 0.0
    end = min(args.end, duration) if detail else duration
    if start >= end:
        raise ValueError("The interval starts at or after the media ends.")

    out = Path(args.out).expanduser().absolute()
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    manifest = {
        "mode": args.mode,
        "status": "incomplete",
        "source": "local",
        "duration_seconds": duration,
        "requested_interval": [start, end],
        "warnings": [],
    }
    manifest_path = out / "manifest.json"
    write(manifest_path, manifest)
    try:
        has_video = any(
            stream["codec_type"] == "video" and not stream.get("disposition", {}).get("attached_pic")
            for stream in streams
        )
        has_audio = any(stream["codec_type"] == "audio" for stream in streams)
        if not has_video:
            manifest["warnings"].append("No motion video stream. Only transcription can supply evidence.")
        step = max(args.interval, (end - start) / args.max_frames)
        count = min(args.max_frames, math.ceil((end - start) / step))
        times = [start + index * step for index in range(count)]
        changes = []
        records = []
        if has_video:
            if not detail and not args.no_scenes and count < args.max_frames:
                try:
                    changes = scene_times(
                        video, start, end, times, args.max_frames - count, manifest["warnings"]
                    )
                except subprocess.TimeoutExpired:
                    manifest["warnings"].append("Scene scan timed out. Using uniform samples.")
                times = sorted(set(times + changes))
            folder = out / "frames"
            folder.mkdir()
            for index, timestamp in enumerate(times):
                target = folder / f"{index:05d}.jpg"
                try:
                    if frame(video, timestamp, target):
                        records.append({
                            "seconds": round(timestamp, 3),
                            "file": target.relative_to(out).as_posix(),
                        })
                    else:
                        manifest["warnings"].append(f"No frame at {timestamp:.3f}s")
                except subprocess.TimeoutExpired:
                    manifest["warnings"].append("Frame extraction timed out. Stopped sampling.")
                    break
                except subprocess.CalledProcessError:
                    manifest["warnings"].append(f"Frame extraction failed at {timestamp:.3f}s")
        write(out / "frames.json", records)
        manifest.update(
            frame_count=len(records),
            requested_frame_count=len(times) if has_video else 0,
            uniform_interval_seconds=step,
            scene_extra_count=len(changes),
            visual_analysis="not performed; agent must inspect JPEGs",
            audio_present=has_audio,
            transcript_status="not requested" if detail or not args.whisper_model else "unavailable",
        )
        if not detail and args.whisper_model and not has_audio:
            manifest["warnings"].append("No audio stream found.")
        if has_audio and not detail and args.whisper_model:
            try:
                rows, language = transcribe(video, args.whisper_model)
                write(out / "transcript.json", rows)
                manifest.update(
                    transcript_status="generated" if rows else "no speech detected",
                    language=language,
                    transcript_segments=len(rows),
                    last_speech_end=rows[-1]["end"] if rows else None,
                )
            except Exception as error:
                manifest["warnings"].append(
                    f"Transcription failed: {type(error).__name__}. "
                    "Check media, model availability and faster-whisper installation."
                )
        if records or manifest["transcript_status"] == "generated":
            manifest["status"] = "extracted"
    finally:
        write(manifest_path, manifest)
    if manifest["status"] == "incomplete":
        raise WatchError("No usable samples or speech. Inspect manifest.json for limitations.")
    print(out.resolve())


class Parser(argparse.ArgumentParser):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, allow_abbrev=False, **kwargs)

    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(2, "Invalid arguments. Use --help for syntax.\n")


def main():
    parser = Parser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    commands.add_parser("doctor", help="Report local tools without showing credentials")
    commands.add_parser("route", help="Classify a platform URL offline").add_argument("url")
    commands.add_parser("youtube", help="Classify a YouTube link offline").add_argument("url")
    for mode in ("local", "detail"):
        media = commands.add_parser(mode)
        media.add_argument("video")
        media.add_argument("--out", required=True)
        media.add_argument("--interval", type=float, default=8 if mode == "local" else 0.5)
        media.add_argument("--max-frames", type=int, default=240)
        media.add_argument("--no-scenes", action="store_true")
        audio = media.add_mutually_exclusive_group()
        audio.add_argument("--no-audio", action="store_true", help="Skip transcription (default)")
        if mode == "local":
            audio.add_argument("--whisper-model", metavar="DIR", help="Local faster-whisper model")
        if mode == "detail":
            media.add_argument("--start", type=float, required=True)
            media.add_argument("--end", type=float, required=True)
    args, unknown = parser.parse_known_args()
    if unknown:
        if args.mode == "youtube":
            parser.exit(2, "V2 youtube takes a URL only. External analysis is retired.\n")
        parser.error("Unexpected arguments.")
    try:
        if args.mode == "doctor":
            doctor()
        elif args.mode in ("route", "youtube"):
            result = route(args.url)
            if args.mode == "youtube" and result["platform"] != "youtube":
                raise ValueError("Use route for other platforms.")
            print(json.dumps(result, indent=2))
        else:
            local(args)
    except subprocess.CalledProcessError:
        print("Error: media command failed.", file=sys.stderr)
        return 1
    except subprocess.TimeoutExpired:
        print("Error: media operation timed out.", file=sys.stderr)
        return 1
    except FileExistsError:
        print("Error: choose a new output directory.", file=sys.stderr)
        return 1
    except (ValueError, WatchError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except (OSError, RuntimeError):
        # OS errors and pathlib resolution failures can include personal paths.
        print("Error: check input/output paths and permissions.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
