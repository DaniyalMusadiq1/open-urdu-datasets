"""Report Klam quality flags without changing source files."""
import argparse
import gzip
import json
import re
from collections import Counter
from pathlib import Path

BOILERPLATE = re.compile(r"copyrighted material|all rights reserved|digitized by", re.IGNORECASE)
PLACEHOLDER = re.compile(r"\b(?:NUM\d*[A-Z]*|\[MASK\]|PLACEHOLDER)\b", re.IGNORECASE)
GLUED_STOP = re.compile(r"۔(?=\w)")
SPACED_PUNCTUATION = re.compile(r"\s+[،۔]")


def flags_for(row, words, min_confidence, min_words):
    text = row["text"]
    flags = []
    source_type = str(row.get("source_type") or "").casefold()
    if source_type == "pdf":
        flags.append("pdf_source")
    confidence = row.get("language_id_confidence")
    if isinstance(confidence, (int, float)) and confidence < min_confidence:
        flags.append("low_language_confidence")
    if BOILERPLATE.search(text):
        flags.append("copyright_boilerplate")
    if PLACEHOLDER.search(text):
        flags.append("placeholder")
    if row.get("script") != "Latin":
        letters = sum(character.isalpha() for character in text)
        latin = len(re.findall(r"[A-Za-z]", text))
        if letters and latin / letters >= 0.20:
            flags.append("high_ascii_letter_share")
        if GLUED_STOP.search(text):
            flags.append("glued_urdu_full_stop")
        if SPACED_PUNCTUATION.search(text):
            flags.append("space_before_urdu_punctuation")
        if re.search(r"[0-9]", text) and re.search(r"[۰-۹٠-٩]", text):
            flags.append("mixed_digit_forms")
    if row.get("task", "text") == "text" and words < min_words:
        flags.append("short_passage")
    return flags


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path, help="JSONL or JSONL.GZ shards")
    parser.add_argument("--min-confidence", type=float, default=0.85)
    parser.add_argument("--min-words", type=int, default=80, help="Whitespace passage threshold")
    parser.add_argument("--examples", type=int, default=3, help="Record IDs to show per flag")
    args = parser.parse_args()
    if not 0 <= args.min_confidence <= 1 or args.min_words < 1 or args.examples < 0:
        parser.error("Confidence must be in [0, 1], passage length positive, and examples nonnegative")

    groups = {}
    examples = {}
    for path in args.files:
        opener = gzip.open if path.suffix == ".gz" else open
        with opener(path, "rt", encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                try:
                    row = json.loads(line)
                    if not isinstance(row, dict) or not isinstance(row.get("text"), str):
                        raise TypeError("Expected an object with a text string")
                except (TypeError, ValueError) as error:
                    raise SystemExit(f"{path}:{line_number}: {error}") from error
                source = row.get("source_id") or "unspecified"
                source_type = row.get("source_type") or "unknown"
                group = groups.setdefault((source, source_type), Counter())
                words = len(row["text"].split())
                flags = flags_for(row, words, args.min_confidence, args.min_words)
                group.update({
                    "records": 1,
                    "whitespace_units": words,
                    "has_confidence": int(isinstance(row.get("language_id_confidence"), (int, float))),
                })
                group.update(flags)
                for flag in flags:
                    matches = examples.setdefault(flag, [])
                    if len(matches) < args.examples:
                        matches.append({"id": row.get("id"), "file": str(path), "line": line_number})
    print(json.dumps({
        "by_source_and_type": [
            {"source": source, "source_type": kind, "counts": counts}
            for (source, kind), counts in sorted(groups.items())
        ],
        "examples_by_flag": examples,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
