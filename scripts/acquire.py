"""Acquisition adapters for watch.py. Platform pages and opaque refs stay with the host."""

from contextlib import closing
import hashlib
import http.client
import ipaddress
import json
import os
import re
import shutil
import socket
import ssl
import subprocess
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import parse_qs, quote, urlencode, urlsplit

if __package__:
    from . import window
else:
    import window


TEXT_LIMIT = 8_000_000
FRAME_LIMIT = 8_000_000
MEDIA_LIMIT = 128 * 1024 * 1024
HOST_ADAPTERS = {
    "youtube-player": "youtube",
    "instagram-player": "instagram",
    "tiktok-player": "tiktok",
    "tiktok-embed": "tiktok",
    "native": None,
    "resolved-file": None,
}
MEDIA_TYPES = {"audio/mpeg", "audio/mp4", "audio/wav", "audio/x-wav", "audio/webm",
               "video/mp4", "video/webm", "video/quicktime", "video/x-matroska",
               "application/octet-stream"}


class AcquisitionError(ValueError):
    """A fixed diagnostic with no upstream content or credentials."""

    def __init__(self, reason):
        self.reason = reason
        super().__init__(reason)


def add_parser(commands):
    parser = commands.add_parser("acquire", help="Acquire and index authorized media or timed evidence")
    parser.add_argument("target", help="Selected local file, public link or host reference")
    parser.add_argument("--out", type=Path, required=True, help="New private evidence directory")
    parser.add_argument("--via", choices=("auto", "direct", "host", "youtube-api", "instagram-api"),
                        default="auto")
    parser.add_argument("--handoff", type=Path, help="Host evidence receipt for --via host")
    parser.add_argument("--track", help="Explicit YouTube caption track ID")
    parser.add_argument("--media-id", help="Explicit Instagram Graph media ID")
    parser.add_argument("--api-version", help="Instagram Graph API version supported by your app")
    parser.add_argument("--whisper-model", help="Optional installed offline speech model")
    parser.add_argument("--speech-seconds", type=int, default=600, help="Maximum initial audio seconds")
    parser.add_argument("--max-frames", type=int, default=36, help="Maximum frames in this evidence bundle")


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False, ensure_ascii=False) + "\n", encoding="utf-8")


def https_parts(url):
    if (len(url) > 8192 or not url.isascii() or not url.isprintable()
            or any(c in url for c in (" ", "\\"))):
        raise AcquisitionError("invalid_https_url")
    try:
        p = urlsplit(url)
        if (p.scheme != "https" or not p.hostname or p.username or p.password is not None
                or p.port not in (443, None) or p.fragment):
            raise AcquisitionError("invalid_https_url")
    except ValueError:
        raise AcquisitionError("invalid_https_url") from None
    return p


def public_addresses(host):
    addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])
        if not ip.is_global or ip.is_multicast:
            raise AcquisitionError("non_public_network_destination")
    return addresses


class PublicHTTPS(http.client.HTTPSConnection):
    """Resolve once and connect to a checked address while verifying TLS for the original host."""

    def connect(self):
        for family, socktype, proto, _, addr in public_addresses(self.host):
            with socket.socket(family, socktype, proto) as raw:
                raw.settimeout(self.timeout)
                try:
                    raw.connect(addr)
                except OSError:
                    continue
                self.sock = self._context.wrap_socket(raw, server_hostname=self.host)
                return
        raise AcquisitionError("connection_failed")


def fetch(url, destination, types, limit, bearer=None):
    p = https_parts(url)
    path = p.path or "/"
    if p.query:
        path += "?" + p.query
    headers = {"Accept-Encoding": "identity", "User-Agent": "Unskim"}
    if bearer:
        headers["Authorization"] = "Bearer " + bearer
    deadline = time.monotonic() + 75
    try:
        with closing(PublicHTTPS(p.hostname, timeout=8, context=ssl.create_default_context())) as conn:
            conn.request("GET", path, headers=headers)
            response = conn.getresponse()
            status = response.status
            if status != 200:
                if status in (401, 403, 451):
                    raise AcquisitionError("http_access_denied")
                if status in (429, 500, 502, 503, 504):
                    raise AcquisitionError("http_temporarily_unavailable")
                if 300 <= status < 400:
                    raise AcquisitionError("redirect_requires_host_resolution")
                raise AcquisitionError("http_resource_unavailable")
            kind = response.getheader("Content-Type", "").split(";")[0].strip().lower()
            if kind not in types:
                raise AcquisitionError("response_is_not_expected_media_or_captions")
            encoding = response.getheader("Content-Encoding", "identity").strip().lower()
            length = response.getheader("Content-Length")
            if encoding != "identity" or (length is not None and not length.isdecimal()):
                raise AcquisitionError("unsupported_transfer")
            if length is not None and int(length) > limit:
                raise AcquisitionError("response_size_limit")
            total = 0
            with destination.open("xb") as output:
                while True:
                    if time.monotonic() > deadline:
                        raise AcquisitionError("transfer_timed_out")
                    chunk = response.read1(min(64 * 1024, limit - total + 1))
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > limit:
                        raise AcquisitionError("response_size_limit")
                    output.write(chunk)
            if not total or (length is not None and total != int(length)):
                raise AcquisitionError("empty_or_incomplete_transfer")
    except (OSError, http.client.HTTPException):
        raise AcquisitionError("network_or_tls_failure") from None


def access_token(name):
    token = os.environ.get(name, "")
    if not re.fullmatch(r"[A-Za-z0-9_.~+/-]{12,4096}=*", token):
        raise AcquisitionError("authorized_api_token_unavailable")
    return token


def identity(target, route):
    try:
        classified = route(target)
    except ValueError:
        return None, target
    url = urlsplit(classified["url"])
    if classified["platform"] == "youtube":
        identifier = parse_qs(url.query)["v"][0]
    else:
        identifier = url.path.rstrip("/").split("/")[-1]
    platform = classified["platform"]
    return platform, platform + ":" + identifier


def fingerprint(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def direct_url(target):
    p = https_parts(target)
    forbidden = ("youtube.com", "youtu.be", "googlevideo.com", "youtube-nocookie.com",
                 "instagram.com", "cdninstagram.com", "facebook.com", "fbcdn.net",
                 "tiktok.com", "tiktokcdn.com", "tiktokv.com")
    if any(p.hostname == name or p.hostname.endswith("." + name) for name in forbidden):
        raise AcquisitionError("use_authorized_platform_adapter")
    return target


def child_file(root, value, limit=None):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_. /-]{1,230}", value):
        raise AcquisitionError("invalid_handoff_path")
    parts = value.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise AcquisitionError("invalid_handoff_path")
    path = root
    for part in parts:
        path = path / part
        if path.is_symlink():
            raise AcquisitionError("invalid_handoff_path")
    if not path.is_file() or (limit is not None and path.stat().st_size > limit):
        raise AcquisitionError("missing_or_oversized_handoff_file")
    return path


def host_receipt(file, target_key, platform, route, gates, max_frames):
    data = json.loads(window.read(file))
    if not isinstance(data, dict) or data.get("schema") != 1:
        raise AcquisitionError("invalid_host_receipt")
    adapter = data.get("adapter")
    if not isinstance(adapter, str) or adapter not in HOST_ADAPTERS:
        raise AcquisitionError("unsupported_host_adapter")
    if HOST_ADAPTERS[adapter] and HOST_ADAPTERS[adapter] != platform:
        raise AcquisitionError("host_platform_mismatch")
    if data.get("status") in gates:
        raise AcquisitionError(data["status"])
    source = data.get("source")
    if (data.get("status") != "authorized" or not isinstance(source, str)
            or identity(source, route)[1] != target_key):
        raise AcquisitionError("unverified_or_wrong_host_item")
    root = file.parent.resolve()
    media = child_file(root, data["media"]) if "media" in data else None
    captions = child_file(root, data["captions"], TEXT_LIMIT) if "captions" in data else None
    if media and adapter not in ("resolved-file", "native"):
        raise AcquisitionError("player_adapter_requires_rendered_evidence")
    frames = data.get("frames", [])
    if not isinstance(frames, list) or len(frames) > max_frames or (media and frames):
        raise AcquisitionError("invalid_host_frame_list")
    samples = []
    for row in frames:
        if not isinstance(row, dict) or not window.valid(row.get("seconds")):
            raise AcquisitionError("invalid_host_frame_time")
        path = child_file(root, row.get("file"), FRAME_LIMIT)
        with path.open("rb") as stream:
            if stream.read(3) != b"\xff\xd8\xff":
                raise AcquisitionError("host_frame_must_be_jpeg")
        samples.append((row["seconds"], path))
    return adapter, media, captions, sorted(samples)


def youtube_captions(target_key, track, scratch):
    if not track or not re.fullmatch(r"[A-Za-z0-9_-]{1,240}", track):
        raise AcquisitionError("explicit_caption_track_required")
    token = access_token("UNSKIM_YOUTUBE_TOKEN")
    base = "https://www.googleapis.com/youtube/v3/captions"
    listing = scratch / "tracks.json"
    fetch(base + "?" + urlencode({"part": "snippet", "videoId": target_key.split(":")[1]}),
          listing, {"application/json"}, TEXT_LIMIT, token)
    tracks = json.loads(window.read(listing)).get("items", [])
    if not any(row.get("id") == track and row.get("snippet", {}).get("videoId") == target_key.split(":")[1]
               for row in tracks):
        raise AcquisitionError("caption_track_not_listed_for_target")
    dest = scratch / "captions.srt"
    fetch(base + "/" + quote(track, safe="") + "?tfmt=srt", dest,
          {"application/octet-stream", "text/plain", "application/x-subrip"}, TEXT_LIMIT, token)
    return dest


def instagram_media(target_key, media_id, version, scratch, route):
    if not re.fullmatch(r"[0-9]{8,32}", media_id or "") or not re.fullmatch(r"v[0-9]{1,3}\.0", version or ""):
        raise AcquisitionError("explicit_media_id_and_api_version_required")
    token = access_token("UNSKIM_INSTAGRAM_TOKEN")
    meta = scratch / "media.json"
    fields = urlencode({"fields": "id,media_type,permalink,shortcode,media_url"})
    fetch(f"https://graph.instagram.com/{version}/{media_id}?{fields}", meta,
          {"application/json"}, TEXT_LIMIT, token)
    row = json.loads(window.read(meta))
    permalink = row.get("permalink")
    if (row.get("id") != media_id or not isinstance(permalink, str)
            or identity(permalink, route)[1] != target_key):
        raise AcquisitionError("api_returned_different_media")
    if row.get("media_type") != "VIDEO" or not isinstance(row.get("media_url"), str):
        raise AcquisitionError("authorized_api_media_unavailable")
    dest = scratch / "media.bin"
    # The access token belongs only on the official API request.
    fetch(row["media_url"], dest, MEDIA_TYPES, MEDIA_LIMIT)
    return dest


def timed_captions(path):
    if not path:
        return []
    rows = list(window.captions(path))
    if not rows or not all(window.valid(row["start"]) and
                           (row["end"] is None or window.valid(row["end"])) for row in rows):
        raise AcquisitionError("no_usable_caption_cues")
    if sum(len(row["text"]) for row in rows) > TEXT_LIMIT // 2:
        raise AcquisitionError("caption_text_budget_exceeded")
    return sorted(rows, key=lambda row: row["start"])


def materialize(stage, adapter, target_key, media, captions, samples, args, extract):
    caption_problem = None
    try:
        cues = timed_captions(captions)
    except (ValueError, OSError):
        if not (media or samples):
            raise AcquisitionError("no_usable_caption_cues") from None
        caption_problem = "Caption parsing failed. Available media evidence was retained."
        cues = []
    if media:
        settings = SimpleNamespace(mode="local", video=media, out=stage, interval=8,
                                   max_frames=args.max_frames, no_scenes=False,
                                   whisper_model=None if cues else args.whisper_model)
        try:
            manifest = extract(settings, adaptive=True, speech_limit=args.speech_seconds, emit=False)
        except (RuntimeError, subprocess.SubprocessError):
            if not cues:
                raise
            manifest = {"warnings": ["Local media extraction produced no usable samples."]}
            stage.mkdir(mode=0o700, exist_ok=True)
    else:
        stage.mkdir(mode=0o700)
        manifest = {"warnings": []}
    frame_index = stage / "frames.json"
    if not frame_index.exists():
        records = []
        if samples:
            (stage / "frames").mkdir()
        for timestamp, file in samples:
            name = f"frames/{len(records):05d}.jpg"
            shutil.copyfile(file, stage / name)
            records.append({"seconds": timestamp, "file": name})
        dump(frame_index, records)
    duration = manifest.get("duration_seconds")
    if cues and duration is not None and any(row["start"] >= duration + 0.5 or
                                             (row["end"] is not None and row["end"] > duration + 2)
                                             for row in cues):
        caption_problem = "Imported caption times exceed media duration. Captions excluded."
        cues = []
    if caption_problem:
        manifest["warnings"].append(caption_problem)
    if cues:
        text_file = stage / "transcript.json"
        dump(text_file, cues)
        if text_file.stat().st_size > TEXT_LIMIT:
            raise AcquisitionError("caption_index_size_limit")
        manifest.update(text_source="aligned_captions", transcript_status="imported", transcript_segments=len(cues))
    frames = json.loads(window.read(frame_index))
    has_text = (stage / "transcript.json").exists() and manifest.get("transcript_segments", 0) > 0
    if not frames and not has_text:
        raise AcquisitionError("no_usable_media_or_timed_evidence")
    manifest.update(schema=1, status="indexed_only", source=adapter, source_key=fingerprint(target_key),
                    frame_count=len(frames), available_channels=(["frames"] if frames else []) +
                    (["timed_text"] if has_text else []),
                    visual_analysis="not performed; open the indexed frames")
    dump(stage / "manifest.json", manifest)
    return manifest


def execute(args, route, extract, gates):
    out = args.out.expanduser().absolute()
    try:
        if not 1 <= args.max_frames <= 120 or not 1 <= args.speech_seconds <= 1800:
            raise AcquisitionError("invalid_sampling_budget")
        if out.exists() or out.is_symlink():
            raise AcquisitionError("choose_new_output_directory")
        platform, target_key = identity(args.target, route)
        adapter = args.via
        if adapter == "auto" and (platform or "://" in args.target):
            recommended = {"youtube": "youtube-player", "instagram": "instagram-player",
                           "tiktok": "tiktok-player"}.get(platform, "resolved-file")
            print(json.dumps({"status": "host_required", "adapter": recommended, "evidence": [],
                              "next": "inspect_authorized_host_or_use_explicit_adapter"}))
            return 1
        if adapter == "auto":
            adapter = "local"
        if args.handoff and adapter != "host":
            raise AcquisitionError("handoff_requires_host_adapter")
        out.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".unskim-", dir=out.parent) as temp:
            scratch = Path(temp)
            media, captions, samples = None, None, []
            if adapter == "local":
                media = Path(args.target).expanduser().resolve(strict=True)
                info = media.stat()
                target_key = f"{media}:{info.st_size}:{info.st_mtime_ns}"
            elif adapter == "direct":
                media = scratch / "media.bin"
                fetch(direct_url(args.target), media, MEDIA_TYPES, MEDIA_LIMIT)
            elif adapter == "host":
                if not args.handoff:
                    raise AcquisitionError("host_receipt_required")
                adapter, media, captions, samples = host_receipt(
                    args.handoff, target_key, platform, route, gates, args.max_frames)
            elif adapter == "youtube-api" and platform == "youtube":
                captions = youtube_captions(target_key, args.track, scratch)
            elif adapter == "instagram-api" and platform == "instagram":
                media = instagram_media(target_key, args.media_id, args.api_version, scratch, route)
            else:
                raise AcquisitionError("platform_adapter_mismatch")
            stage = scratch / "evidence"
            manifest = materialize(stage, adapter, target_key, media, captions, samples, args, extract)
            # mkdir fails on a concurrent destination, including an empty directory.
            out.mkdir(mode=0o700)
            try:
                for file in stage.iterdir():
                    file.rename(out / file.name)
            except OSError:
                shutil.rmtree(out)
                raise
        print(json.dumps({"status": manifest["status"], "adapter": adapter,
                          "channels": manifest["available_channels"], "frame_count": manifest["frame_count"]}))
        return 0
    except AcquisitionError as error:
        reason = error.reason
    except (ValueError, RuntimeError, OSError, KeyError, TypeError, AttributeError, OverflowError,
            subprocess.SubprocessError):
        reason = "invalid_input_or_extraction_failed"
    print(json.dumps({"status": "unavailable", "reason": reason, "evidence": []}))
    return 1
