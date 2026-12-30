#!/usr/bin/env python3
"""Measure word error rate on short, authorized, aligned samples without printing words."""
import argparse
import json
import re
import unicodedata
from pathlib import Path


def words(path):
    if path.stat().st_size > 1_000_000:
        raise ValueError("Use short aligned samples under 1 MB.")
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".json":
        data = json.loads(text)
        if not isinstance(data, list) or not all(
            isinstance(row, dict) and isinstance(row.get("text"), str) for row in data
        ):
            raise ValueError("Expected a transcript JSON array with text in every row.")
        text = " ".join(row["text"] for row in data)
    elif path.suffix.lower() != ".txt":
        raise ValueError("Use plain .txt or Unskim transcript .json files.")
    normalized = unicodedata.normalize("NFC", text).casefold().replace("’", "'")
    tokens = re.findall(r"[^\W_]+(?:'[^\W_]+)*", normalized)
    if len(tokens) > 2000:
        raise ValueError("Select a shorter interval of at most 2,000 words.")
    return tokens


def measure(reference, hypothesis):
    if not reference:
        raise ValueError("A nonempty reference transcript is required.")
    previous = list(range(len(hypothesis) + 1))
    for i, correct in enumerate(reference, 1):
        row = [i]
        for j, observed in enumerate(hypothesis, 1):
            row.append(min(previous[j] + 1, row[-1] + 1, previous[j - 1] + (correct != observed)))
        previous = row
    return {"reference_words": len(reference), "edits": previous[-1],
            "wer": previous[-1] / len(reference)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("hypothesis", type=Path)
    args = parser.parse_args()
    try:
        result = measure(words(args.reference), words(args.hypothesis))
    except (OSError, UnicodeError, json.JSONDecodeError):
        parser.error("Cannot read the two UTF-8 samples. Check paths and file formats.")
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
