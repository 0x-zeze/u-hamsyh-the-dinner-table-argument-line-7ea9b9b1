#!/usr/bin/env python3
"""Write the dinner table argument line entry to the required output paths."""

import os
from pathlib import Path

ENTRY = (
    "If you have to call your mashed potatoes rustic, "
    "your arm gave out halfway through the pot and everyone here knows it."
)


def write_entry(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "entry.txt").write_text(ENTRY, encoding="utf-8")


def main() -> None:
    default_dir = Path("/output")
    write_entry(default_dir)

    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if env_dir:
        target_dir = Path(env_dir)
        if target_dir.resolve() != default_dir.resolve():
            write_entry(target_dir)


if __name__ == "__main__":
    main()
