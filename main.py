#!/usr/bin/env python3
"""Write one printer excuse to /output/entry.txt.

The joke is built from three concrete beats rather than a stock
"paper jam" complaint:

1. a deadline-flavoured timestamp (8:47am) and a thesis cover sheet;
2. the absurd refusal reason -- cyan is low for black-only text;
3. the kicker: minutes earlier the same machine happily produced
   200 full-color flyers for a lost cat.

Output is deterministic: exactly the same UTF-8 bytes are written on
every run, the entry gate (1-160 characters, not only whitespace) is
enforced before anything touches disk, and the written file is read
back and compared byte-for-byte with the intended payload.
"""

from pathlib import Path

LINE = (
    "At 8:47am it refused my black-text thesis cover sheet because cyan "
    "was low — 12 minutes after printing 200 full-color lost-cat flyers."
)

MIN_CHARS = 1
MAX_CHARS = 160

# Preferred destination first; the relative path is a graceful
# fallback for environments where /output cannot be created or
# written (for example, a plain local checkout without permissions).
DESTINATIONS = (Path("/output/entry.txt"), Path("output/entry.txt"))


def build_payload(line: str = LINE) -> bytes:
    """Return the entry as UTF-8 bytes, enforcing the entry gate.

    The payload is the single line plus one trailing newline. The
    character limit is checked against the whole payload, newline
    included, so the file can never drift over the gate. Leading or
    trailing spaces are rejected so the visible line is exactly the
    judged line.
    """
    if not line.strip():
        raise ValueError("entry must not be only whitespace")
    if line != line.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    payload_text = line + "\n"
    if not MIN_CHARS <= len(payload_text) <= MAX_CHARS:
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, "
            f"got {len(payload_text)}"
        )
    return payload_text.encode("utf-8")


def write_payload(payload: bytes) -> Path:
    """Write ``payload`` to the first usable destination.

    Each candidate directory is created as needed. After writing,
    the file is read back and verified byte-identical; a mismatch
    is treated as a failure of that destination. The path actually
    written is returned. If no destination works, the last OSError
    is re-raised so the failure is loud rather than silent.
    """
    last_error: OSError | None = None
    for destination in DESTINATIONS:
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(payload)
            if destination.read_bytes() != payload:
                raise OSError(f"read-back mismatch for {destination}")
            return destination
        except OSError as error:
            last_error = error
    assert last_error is not None  # DESTINATIONS is non-empty
    raise last_error


def main() -> None:
    write_payload(build_payload())


if __name__ == "__main__":
    main()
