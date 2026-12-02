"""The Houseplant's Complaint, One Line -- Make Fun bounty entry (Akun 2).

Writes one single-line text message, as sent by a thirsty sansevieria
to its owner after a week without water, to
``<MAKEFUN_OUTPUT_DIR>/entry.txt``.

Pure stdlib, deterministic, no network. The entry text is checked by
:func:`validate_entry` before anything is written; after writing, the
file is read back and compared byte-for-byte with what was intended,
so a truncated or re-encoded write can never slip through.
"""

import os

ENTRY = (
    "Day seven without water: this sansevieria's will leaves the "
    "windowsill to the cactus, and you're uninvited to my funeral."
)

MAX_CHARS = 140
MAX_WORDS = 20


def build_entry() -> str:
    """Return the single-line houseplant complaint."""
    return ENTRY


def validate_entry(text: str) -> str:
    """Enforce the bounty rules: 1-140 chars, at most 20 words, one line,
    no leading or trailing whitespace."""
    if not isinstance(text, str):
        raise TypeError("entry must be a string")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(
            f"entry must be 1-{MAX_CHARS} chars, got {len(text)}"
        )
    if len(text.split()) > MAX_WORDS:
        raise ValueError(
            f"entry must be at most {MAX_WORDS} words, "
            f"got {len(text.split())}"
        )
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    return text


def write_entry(text: str, out_dir: str) -> str:
    """Write ``entry.txt`` directly (explicit UTF-8, no trailing newline,
    mode 0644) and verify the round-trip is byte-identical."""
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    payload = text.encode("utf-8")
    with open(path, "wb") as f:
        f.write(payload)
    os.chmod(path, 0o644)
    with open(path, "rb") as f:
        written = f.read()
    if written != payload:
        raise ValueError("round-trip check failed: entry.txt differs from entry")
    return path


def main() -> None:
    entry = validate_entry(build_entry())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    write_entry(entry, out_dir)


if __name__ == "__main__":
    main()
