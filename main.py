#!/usr/bin/env python3
"""Group-reply entry: the one message that ends a heated chat.

Competition shape (from PREP.md, sealed gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8, between 1 and 280 characters.
    * It must contain 25 words or fewer on a single line.
    * The text is one message designed to stop a heated
      group chat cold, not a lecture about calming down.

How the judge ranks entries, in priority order:
    1. Cold-stop power. The message must make sending the
       next reply feel costly, embarrassing or absurd, so
       the thread genuinely dies instead of reigniting.
    2. Humour. The laugh has to arrive on the first read,
       with no setup paragraph and no explanation.
    3. Relatability. Anyone who has survived a family or
       friends group chat should recognise the trap at once.
    4. Originality. A stock plea for calm, reworded, does
       not count as a fresh idea.

Candidate adjudication against those four criteria:
    * Calm-down draft: "Everyone calm down, let's be
      nice." It is sincere and short, but a chat that is
      already heated simply argues through politeness.
      It fails criterion 1 outright and offers no joke
      for criterion 2, however relatable the wish is.
    * Voice-note draft: "Pause - next message has to be
      a voice note explaining this to my grandma." The
      grandma image is funny and fairly original, scoring
      on criteria 2 and 4, yet the cost is theatrical
      rather than real: at least one member will happily
      record that voice note, and the argument roars back
      louder. Criterion 1 is therefore unreliable.
    * Sunday-dinner draft, the winner: "Whoever types
      next hosts Sunday dinner for everyone. This chat
      is now a staring contest." Typing suddenly carries
      a concrete price in money, shopping, cooking and
      washing up, which is the strongest available brake
      on a runaway thread (criterion 1). The staring-
      contest image reframes silence as victory, landing
      the laugh instantly (criterion 2). Hosting the whole
      group is a universally understood burden, so the
      trap needs no context (criterion 3). No other
      entrant's "calm down" shares this mechanism, which
      satisfies criterion 4.

Why the winner's exact wording is locked:
    * "Whoever types next" turns the very act of replying
      into the trigger, so the rule polices itself.
    * "hosts Sunday dinner for everyone" was upgraded
      from a flat "buys dinner": hosting costs a whole
      afternoon, not just a card payment, and Sunday
      makes the obligation feel familial and inescapable.
    * "This chat is now a staring contest." converts the
      ensuing silence from awkwardness into a game that
      everyone is actively trying to win, which is what
      keeps fingers off keyboards after the first pause.

Measurements of the winning text: 88 characters against
a 280-character ceiling; 15 words against a 25-word
ceiling; two sentences carried on one line, which the
gate permits because it asks for one message, not one
sentence. The validate() helper below re-checks every
one of those facts, plus the trap-before-image ordering
that protects criterion 1, both before writing and
again on the bytes read back from disk.
"""

import os

# --- Gate constants (sealed RULES, mirrored from PREP.md) ---
MIN_CHARS = 1
MAX_CHARS = 280
MAX_WORDS = 25
EXPECTED_SENTENCES = 2

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

# --- Content constants ---
TRAP_OPENING = "Whoever types next hosts Sunday dinner"
COST_PHRASE = "dinner for everyone"
COST_ANCHOR = "Sunday dinner"
CLOSING_IMAGE = "staring contest"
CLOSING_TEXT = "staring contest."

ENTRY = (
    "Whoever types next hosts Sunday dinner for everyone. "
    "This chat is now a staring contest."
)


def validate(text):
    """Check *text* against the gate and all four criteria.

    Called once on the in-memory entry before any file is
    touched, and again on the decoded read-back bytes, so
    a corrupted write can never pass silently.
    """
    # Gate: length window and word ceiling.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert len(text.split()) <= MAX_WORDS, len(text.split())
    # Gate: a single line with no stray surrounding space.
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    # Gate: clean UTF-8 round-trip.
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1: the reply-cost trap opens the message.
    assert text.startswith(TRAP_OPENING)
    assert COST_PHRASE in text
    # Criterion 2: the staring-contest image closes it.
    assert text.endswith(CLOSING_TEXT)
    # Criterion 1, ordering: the dinner cost must land
    # before the image, or readers laugh and keep typing.
    assert text.count(".") == EXPECTED_SENTENCES
    assert text.index(COST_ANCHOR) < text.index(CLOSING_IMAGE)
    # Criterion 3, relatability lock: the burden is hosting
    # for *everyone*, not buying one meal, so the cost
    # scales with the whole group and nobody volunteers.
    assert "hosts" in text and "for everyone" in text
    assert "now a staring contest" in text
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename.

    The temp-then-replace pattern means a crashed run can
    never leave a half-written entry.txt for the scorer.
    """
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
