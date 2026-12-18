#!/usr/bin/env python3
"""The one reply that ends any group-chat argument (round 2).

Round 1 debrief (rank 3131 of 4090, score 428714): the
Sunday-dinner hosting trap was not fresh -- the entry
ranked 3129 is titled "Whoever Replies Next Hosts", so
the judge had the same mechanism on both sides and our
originality (criterion 4) scored nothing. The two-beat
setup also spent words before the laugh arrived.

Round 2 candidates, weighed on the sealed brief in order
(cold-stop power, genuine laugh, relatability,
originality, punch within 25 words):

  * Haiku rule: "New rule: next reply must be a haiku.
    Anger is hard in 5-7-5." Funny and fresh, but it
    invites replies -- the argument survives as a game
    instead of dying. Weak on criterion 1.
  * Screenshot evidence: "Screenshot taken. This chat
    is now evidence, and whoever types next is
    testifying." The cost is real, yet the joke needs
    two steps (screenshot, then testimony) before it
    lands, and the laugh is thinner. Middling on 2.
  * Mum added, the winner: "I've added my mum to this
    chat. She can see everything, and she's already
    typing..." The first clause is the cold stop: every
    next word is now written for a parent who has read
    the whole thread, so typing becomes embarrassing
    at once (criterion 1). "Already typing" is the
    dread every group-chat survivor knows -- the laugh
    arrives on the first read (criteria 2 and 3). No
    hosting, no calm-down plea, no stock mechanism
    (criterion 4). Fifteen words, zero filler
    (criterion 5).

Wording locks: the mum must arrive in the first clause
or the stop comes too late; "can see everything" must
precede the typing punchline, because the dread only
works once the reader knows she has the full history;
the line ends mid-threat on "typing..." so the silence
after it is the joke completing itself.

Gate (sealed RULES): /output/entry.txt, UTF-8, 1-280
characters, one message of at most 25 words.
"""

import os

ENTRY = (
    "I've added my mum to this chat. "
    "She can see everything, and she's already typing..."
)

MAX_CHARS = 280
MAX_WORDS = 25
MUM_HOOK = "I've added my mum to this chat."
HISTORY_CLAIM = "can see everything"
PUNCHLINE = "already typing..."
FILLER_WORDS = ("please", "calm", "sorry", "everyone just")


def check_entry(text):
    """Re-check the gate and each brief criterion in code."""
    assert 1 <= len(text) <= MAX_CHARS, len(text)
    assert len(text.split()) <= MAX_WORDS, len(text.split())
    assert "\n" not in text and text.strip() == text
    assert text.encode("utf-8").decode("utf-8") == text
    # Criterion 1: the cold stop opens the message.
    assert text.startswith(MUM_HOOK)
    # Criterion 1 ordering: full-history dread before the
    # typing threat, or the punchline has no teeth.
    assert text.index(HISTORY_CLAIM) < text.index(PUNCHLINE)
    # Criterion 2: the line ends on the punchline itself.
    assert text.endswith(PUNCHLINE)
    # Criterion 5: no filler, no plea for calm.
    lowered = text.lower()
    for word in FILLER_WORDS:
        assert word not in lowered, word
    # Two sentences: arrival, then consequence. The mum
    # and the typing threat each appear exactly once --
    # a second mention would explain a joke that must
    # land unexplained.
    assert text.count(". ") == 1
    assert text.count("mum") == 1
    assert text.count("typing") == 1
    assert "  " not in text
    return text


def output_directory():
    """Scorer's /output if present, else a local folder.

    MAKEFUN_OUTPUT_DIR overrides both, which lets a
    grader-style simulation point the program at a
    root-owned directory it must not chmod.
    """
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if override:
        return override
    return "/output" if os.path.isdir("/output") else "output"


def write_entry(directory, text):
    """Write entry.txt atomically with a readable mode.

    The directory itself is never chmodded: on the
    grader it is a root-owned mountpoint and chmod
    there raises EPERM. Only the file gets mode 0644,
    guarded so a failed chmod cannot fail the run.
    """
    os.makedirs(directory, exist_ok=True)
    destination = os.path.join(directory, "entry.txt")
    staging = destination + ".tmp"
    with open(staging, "w", encoding="utf-8") as handle:
        handle.write(text)
    try:
        os.chmod(staging, 0o644)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, 0o644)
    except OSError:
        pass
    return destination


def main():
    checked = check_entry(ENTRY)
    path = write_entry(output_directory(), checked)
    with open(path, "rb") as handle:
        landed = handle.read()
    assert landed == checked.encode("utf-8"), landed
    check_entry(landed.decode("utf-8"))
    words = len(checked.split())
    print(f"wrote {path} ({len(checked)} chars, {words} words)")


if __name__ == "__main__":
    main()
