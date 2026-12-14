#!/usr/bin/env python3
"""Taste of Home: One Line, One Trick.

Writes one single-line entry to ``entry.txt`` inside the output
directory.  The line names a dish, gives exactly one concrete trick
that anyone can copy tonight, and lets a small family scene carry
the smile at the end.

The program uses only the Python standard library.  It validates
the entry before writing anything, so a careless future edit fails
loudly instead of quietly producing an out-of-spec file.
"""

import os
import sys
from pathlib import Path


# The champion line, split into readable pieces so each beat of the
# sentence stays visible while editing.  Joined, the pieces must
# reproduce the entry character for character.
ENTRY_PARTS = (
    "Our fried chicken rests 9 minutes on a wire rack over the sink, ",
    "skin crackling loud enough that Grandpa turns his hearing aid ",
    "down and steals the crispiest thigh.",
)

ENTRY = "".join(ENTRY_PARTS)

# Hard limits from the bounty brief: one line, 1-200 characters.
MIN_LENGTH = 1
MAX_LENGTH = 200

# The exact length of the champion line.  Pinning it here means any
# accidental edit to the wording is caught before submission.
EXPECTED_LENGTH = 162

# Beats the line must keep: the dish itself, the one trick (a timed
# rest on a wire rack), and the sensory proof that the trick works.
REQUIRED_BEATS = (
    "fried chicken",
    "9 minutes",
    "wire rack",
    "crackling",
    "Grandpa",
)


def validate_entry(entry: str) -> None:
    """Raise ``ValueError`` if the entry breaks any brief rule."""
    if not isinstance(entry, str):
        raise ValueError("entry must be a string")

    if not MIN_LENGTH <= len(entry) <= MAX_LENGTH:
        raise ValueError(
            f"entry length {len(entry)} outside "
            f"{MIN_LENGTH}-{MAX_LENGTH} characters"
        )

    if len(entry) != EXPECTED_LENGTH:
        raise ValueError(
            f"entry length {len(entry)} != expected {EXPECTED_LENGTH}; "
            "the champion line was edited"
        )

    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")

    if entry != entry.strip():
        raise ValueError("entry must not have leading/trailing space")

    if entry.startswith(('"', "'")) and entry.endswith(('"', "'")):
        raise ValueError("entry must not be wrapped in quotes")

    lowered = entry.lower()
    for beat in REQUIRED_BEATS:
        if beat.lower() not in lowered:
            raise ValueError(f"entry is missing required beat: {beat!r}")


def entry_digest(entry: str) -> int:
    """Return a tiny checksum so silent wording drift is visible."""
    total = 0
    for position, character in enumerate(entry, start=1):
        total = (total + position * ord(character)) % 1000003
    return total


def output_directory() -> Path:
    """Return where ``entry.txt`` belongs.

    The grader writes to ``/output``; the ``MAKEFUN_OUTPUT_DIR``
    environment variable overrides that for local runs and tests.
    """
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if override:
        return Path(override)
    return Path("/output")


def main() -> int:
    """Validate the entry, then write it exactly, no newline."""
    try:
        validate_entry(ENTRY)
    except ValueError as exc:
        print(f"invalid entry: {exc}", file=sys.stderr)
        return 1

    target_dir = output_directory()
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.txt"

    # Write bytes directly so the file is UTF-8 with no trailing
    # newline and no platform newline translation.
    target.write_bytes(ENTRY.encode("utf-8"))

    print(
        f"wrote {len(ENTRY)} characters to {target} "
        f"(checksum {entry_digest(ENTRY)})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
