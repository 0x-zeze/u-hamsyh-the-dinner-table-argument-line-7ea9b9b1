#!/usr/bin/env python3
"""The Dinner Table Argument Line competition entry.

Writes a single 118-character plain-text unpopular food opinion to /output/entry.txt
and, when MAKEFUN_OUTPUT_DIR is set, to $MAKEFUN_OUTPUT_DIR/entry.txt.

Why this line: calling lumpy mashed potatoes "rustic" is a universal dinner-table
euphemism, and naming it directly ("your arm gave out", "everyone here knows it")
lands as a fast, visual punchline a guest would actually blurt out mid-meal.
"""

import os
from pathlib import Path

ENTRY = (
    "If you have to call your mashed potatoes rustic, "
    "your arm gave out halfway through the pot and everyone here knows it."
)


DEFAULT_OUTPUT_DIR = Path("/output")
ENTRY_FILENAME = "entry.txt"


def resolve_output_dirs() -> list[Path]:
    dirs = [DEFAULT_OUTPUT_DIR]
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if env_dir:
        target_dir = Path(env_dir)
        if target_dir.resolve() != DEFAULT_OUTPUT_DIR.resolve():
            dirs.append(target_dir)
    return dirs


def write_entry(directory: Path, content: str) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / ENTRY_FILENAME).write_bytes(content.encode("utf-8"))


def main() -> None:
    for directory in resolve_output_dirs():
        write_entry(directory, ENTRY)


if __name__ == "__main__":
    main()
