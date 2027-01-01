#!/usr/bin/env python3
"""Check Unskim runtime files and report optional local tools without using the network."""

import argparse
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

REQUIRED = (
    "SKILL.md", "VERSION", "LICENSE", "requirements.txt", "requirements-transcription.txt",
    "agents/openai.yaml", "scripts/watch.py", "scripts/acquire.py", "scripts/tiktok-embed.cjs", "scripts/window.py", "scripts/check_install.py",
    "references/retrieval.md", "references/windows.md", "references/reasoning.md",
    "references/teaching.md",
)


def inspect(root, model=None):
    missing = []
    for name in REQUIRED:
        try:
            path = root / name
            if not path.is_file() or path.stat().st_size == 0:
                missing.append(name)
        except OSError:
            missing.append(name)

    manifest_ok = False
    version = None
    if "SKILL.md" not in missing and "VERSION" not in missing:
        try:
            version = (root / "VERSION").read_text(encoding="utf-8").strip()
            if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
                version = None
            skill = (root / "SKILL.md").read_text(encoding="utf-8")
            header = re.match(r"\A---\n(.*?)\n---\n", skill, re.DOTALL)
            manifest_ok = bool(
                version and header
                and re.search(r"^name: unskim$", header[1], re.MULTILINE)
                and re.search(r'^  version: "' + re.escape(version) + r'"$', header[1], re.MULTILINE)
            )
        except (OSError, UnicodeError):
            pass

    optional = {
        "ffmpeg": bool(shutil.which("ffmpeg")),
        "ffprobe": bool(shutil.which("ffprobe")),
        "faster_whisper_found": importlib.util.find_spec("faster_whisper") is not None,
        "numpy_found": importlib.util.find_spec("numpy") is not None,
        "local_model_files": (
            all((model / name).is_file() for name in ("model.bin", "tokenizer.json"))
            if model is not None else None
        ),
    }
    return {
        "skill_ready": not missing and manifest_ok,
        "version": version,
        "missing_or_empty_files": missing,
        "skill_metadata_valid": manifest_ok,
        "python": ".".join(map(str, sys.version_info[:3])),
        "optional": optional,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--model", type=Path, help="Also check a local Whisper model folder")
    args = parser.parse_args()
    report = inspect(args.root.expanduser(), args.model.expanduser() if args.model else None)
    print(json.dumps(report, indent=2))
    return 0 if report["skill_ready"] else 1


if __name__ == "__main__":
    sys.exit(main())
