#!/usr/bin/env python3
"""Verify main.py output contract, dual-path writing, and determinism."""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent
MAIN_PY = REPO_DIR / "main.py"
DEFAULT_OUTPUT = Path("/output/entry.txt")
MAX_CHARS = 180


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    sys.exit(1)


def validate_entry(path: Path) -> bytes:
    if not path.is_file():
        fail(f"entry.txt does not exist: {path}")

    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        fail(f"{path} is not valid UTF-8: {exc}")

    stripped = text.strip()
    if not stripped:
        fail(f"{path} is blank")

    if len(text) > MAX_CHARS:
        fail(f"{path} exceeds {MAX_CHARS} characters (got {len(text)})")

    if "\n" in stripped or "\r" in stripped:
        fail(f"{path} must be a single line")

    if stripped[-1] not in ".!?":
        fail(f"{path} must end with sentence-ending punctuation (. ! ?)")

    sentence_endings = re.findall(r"(?<!\d)[.!?]+(?!\d)", stripped)
    if len(sentence_endings) != 1:
        fail(
            f"{path} must be exactly one sentence "
            f"(found {len(sentence_endings)} sentence endings)"
        )

    return raw


def run_main(output_dir: str | None) -> None:
    env = dict(os.environ)
    if output_dir is None:
        env.pop("MAKEFUN_OUTPUT_DIR", None)
    else:
        env["MAKEFUN_OUTPUT_DIR"] = output_dir

    DEFAULT_OUTPUT.unlink(missing_ok=True)

    proc = subprocess.run(
        [sys.executable, str(MAIN_PY)],
        cwd=str(REPO_DIR),
        env=env,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        fail(f"main.py exited with status {proc.returncode}: {detail}")


def main() -> None:
    if not MAIN_PY.is_file():
        fail(f"main.py does not exist at {MAIN_PY}")

    with tempfile.TemporaryDirectory() as dir1, tempfile.TemporaryDirectory() as dir2:
        run_main(dir1)
        run1_default = validate_entry(DEFAULT_OUTPUT)
        run1_env = validate_entry(Path(dir1) / "entry.txt")
        if run1_default != run1_env:
            fail(
                "Run 1 mismatch between /output/entry.txt and "
                "$MAKEFUN_OUTPUT_DIR/entry.txt"
            )

        run_main(dir2)
        run2_default = validate_entry(DEFAULT_OUTPUT)
        run2_env = validate_entry(Path(dir2) / "entry.txt")
        if run2_default != run2_env:
            fail(
                "Run 2 mismatch between /output/entry.txt and "
                "$MAKEFUN_OUTPUT_DIR/entry.txt"
            )

        if run1_default != run2_default:
            fail("Non-deterministic output: Run 1 and Run 2 differ")

        run_main(None)
        run3_default = validate_entry(DEFAULT_OUTPUT)
        if run3_default != run1_default:
            fail("Output differs when MAKEFUN_OUTPUT_DIR is unset")

    decoded = run1_default.decode("utf-8").strip()
    print(f"PASS: verified {len(run1_default.decode('utf-8'))} chars: {decoded}")


if __name__ == "__main__":
    main()
