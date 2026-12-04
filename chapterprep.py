#!/usr/bin/env python3
"""Check and format a plain-text chapter list before uploading a video."""
import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import sys


@dataclass(frozen=True)
class Chapter:
    line: int
    start: int
    title: str


def timestamp(text):
    if not re.fullmatch(r"[0-9]{1,6}(?::[0-5][0-9]){1,2}", text):
        raise ValueError(f"{text!r}: expected M:SS or H:MM:SS")
    parts = list(map(int, text.split(":")))
    return sum(value * 60 ** i for i, value in enumerate(reversed(parts)))


def formatted(seconds, hours):
    h, remainder = divmod(seconds, 3600)
    m, s = divmod(remainder, 60)
    return f"{h:02}:{m:02}:{s:02}" if hours else f"{m:02}:{s:02}"


def parse(text):
    chapters, errors = [], []
    for line, raw in enumerate(text.splitlines(), 1):
        content = raw.strip()
        if not content or content.startswith("#"):
            continue
        pieces = content.split(maxsplit=1)
        if len(pieces) != 2:
            errors.append(f"line {line}: a timestamp and title are required")
            continue
        try:
            start = timestamp(pieces[0])
        except ValueError as exc:
            errors.append(f"line {line}: {exc}")
            continue
        chapters.append(Chapter(line, start, pieces[1]))
    return chapters, errors


def audit(chapters, duration):
    errors = []
    if len(chapters) < 3:
        errors.append("at least three chapters are required")
    if chapters and chapters[0].start != 0:
        errors.append(f"line {chapters[0].line}: first timestamp must be 00:00")
    for first, second in zip(chapters, chapters[1:]):
        if first.start >= second.start:
            errors.append(f"line {second.line}: timestamps must strictly increase")
        elif second.start - first.start < 10:
            errors.append(f"line {first.line}: chapter is shorter than 10 seconds")
    if duration is not None and chapters:
        for index, chapter in enumerate(chapters):
            if chapter.start >= duration:
                errors.append(f"line {chapter.line}: timestamp is at or beyond video end")
            elif index == len(chapters) - 1 and duration - chapter.start < 10:
                errors.append(f"line {chapter.line}: last chapter is shorter than 10 seconds")
    return errors


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("chapters", help="UTF-8 chapter list file, or - for stdin")
    cli.add_argument("--duration", help="optional total video duration, M:SS or H:MM:SS")
    cli.add_argument("--check", action="store_true", help="check only; do not print the formatted list")
    args = cli.parse_args(argv)
    try:
        duration = timestamp(args.duration) if args.duration is not None else None
        if duration == 0:
            raise ValueError("video duration must be greater than zero")
        if args.chapters == "-":
            data = sys.stdin.buffer.read().decode("utf-8-sig")
        else:
            data = Path(args.chapters).read_text(encoding="utf-8-sig")
    except (OSError, ValueError) as exc:
        print(f"chapterprep: {exc}", file=sys.stderr)
        return 2
    chapters, errors = parse(data)
    if not errors:
        errors = audit(chapters, duration)
    if errors:
        for error in errors:
            print(f"chapterprep: {error}", file=sys.stderr)
        return 1
    if not args.check:
        hours = chapters[-1].start >= 3600 or (duration is not None and duration >= 3600)
        for chapter in chapters:
            print(f"{formatted(chapter.start, hours)} {chapter.title}")
    if duration is None:
        print("chapterprep: no duration supplied; the last chapter's length was not checked.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
