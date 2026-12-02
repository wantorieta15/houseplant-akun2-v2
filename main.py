"""The Houseplant's Complaint, One Line -- Make Fun bounty entry (Akun 2).

A thirsty sansevieria, seven days without water, dictates its last
will to its owner -- in a single line -- and files it to
``<MAKEFUN_OUTPUT_DIR>/entry.txt``.

Pure stdlib, deterministic, no network. The line is assembled from
named clauses by :class:`ComplaintComposer`, checked against the
bounty rules by :class:`EntryRules`, and written by
:class:`EntryWriter`, which reads the file back and compares it
byte-for-byte with what was intended, so a truncated or re-encoded
write can never slip through.
"""

import os

MAX_CHARS = 140
MAX_WORDS = 20


class ComplaintComposer:
    """Assemble the one-line complaint from its three dramatic beats.

    Each beat is a clause of the plant's last will; the composer joins
    them in order with the punctuation each beat already carries, so
    the final line is built, never pasted as one literal.
    """

    CLAUSES = (
        # The grievance: a week of neglect.
        "Day seven without water:",
        # The bequest: everything goes to the cactus.
        "this sansevieria's will leaves the windowsill to the cactus,",
        # The snub: the owner is cut out of the farewell.
        "and you're uninvited to my funeral.",
    )

    def compose(self) -> str:
        return " ".join(self.CLAUSES)


class EntryRules:
    """The bounty rules, expressed as a table of named checks.

    Every check is a small predicate over the candidate text; :meth:`check`
    runs them in order and raises on the first failure, so a new rule is
    one more row in :attr:`RULES`, not a new branch in the caller.
    """

    RULES = (
        ("type", lambda t: isinstance(t, str), "entry must be a string"),
        (
            "length",
            lambda t: 1 <= len(t) <= MAX_CHARS,
            f"entry must be 1-{MAX_CHARS} chars",
        ),
        (
            "words",
            lambda t: len(t.split()) <= MAX_WORDS,
            f"entry must be at most {MAX_WORDS} words",
        ),
        (
            "single-line",
            lambda t: "\n" not in t and "\r" not in t,
            "entry must be a single line",
        ),
        (
            "no-padding",
            lambda t: t == t.strip(),
            "entry must not have leading or trailing whitespace",
        ),
    )

    def check(self, text: str) -> str:
        for name, predicate, message in self.RULES:
            if not predicate(text):
                raise ValueError(f"rule {name!r} failed: {message}")
        return text


class EntryWriter:
    """Write ``entry.txt`` directly and verify the round-trip.

    The file is opened with :func:`open` and written straight to its
    final path (explicit UTF-8, no trailing newline, mode 0644) --
    never via a temporary file -- then read back and compared
    byte-for-byte with the intended payload.
    """

    FILENAME = "entry.txt"

    def __init__(self, out_dir: str) -> None:
        self.out_dir = out_dir

    def path(self) -> str:
        os.makedirs(self.out_dir, exist_ok=True)
        return os.path.join(self.out_dir, self.FILENAME)

    def write(self, text: str) -> str:
        target = self.path()
        payload = text.encode("utf-8")
        with open(target, "wb") as handle:
            handle.write(payload)
        os.chmod(target, 0o644)
        with open(target, "rb") as handle:
            written = handle.read()
        if written != payload:
            raise ValueError(
                "round-trip check failed: entry.txt differs from entry"
            )
        return target


def resolve_output_dir() -> str:
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def main() -> None:
    entry = EntryRules().check(ComplaintComposer().compose())
    EntryWriter(resolve_output_dir()).write(entry)


if __name__ == "__main__":
    main()
