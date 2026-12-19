#!/usr/bin/env python3
"""The one reply that ends any group-chat argument (round 3).

Round 1 debrief (rank 3131 of 4090, score 428714): the
Sunday-dinner hosting trap was not fresh -- a neighbouring
entry used the same hosting mechanism, so originality
(criterion 4) scored nothing, and the two-beat setup spent
words before the laugh arrived.

Round 2 debrief (rank 225 of 4801, score 629275): the
mum mechanism worked. "I've added my mum to this chat.
She can see everything, and she's already typing..."
climbed from round 1's rank 3131 to 225 because the first
clause stops the room cold and "already typing" is dread
every group-chat survivor recognises. The mechanism is
proven; round 3 tightens its wording instead of swapping
it for an untested joke.

Sealed brief, in order: (1) cold-stop power, (2) genuine
laugh, (3) relatability, (4) originality, (5) punch
within 25 words. Gate: /output/entry.txt, UTF-8, 1-280
characters, one message of at most 25 words.

Round 3 adjudication:

  * Shipped v3: "I've added my mum to this chat. She's
    read everything — and she's already typing..."
    Two surgical changes to the proven v2 line.
    "She's read everything" is past tense: the damage is
    already done and she holds the full history, where
    v2's "can see everything" only promised she could
    look. Past-tense exposure raises the stakes at once
    (criteria 1 and 3). The em dash puts a beat of
    silence before "already typing...", so the punch
    lands last, after a held breath (criteria 2 and 5).
    Mum still arrives in clause one; the 629275
    mechanism is tightened, not swapped (criterion 4).
  * Rejected A -- screenshot-evidence / testifying line:
    the cost is real, but the joke needs two steps
    (screenshot, then testimony) before it lands, and
    the laugh is thinner for it. Middling on criterion
    2, and weaker than a mechanism already ranked 225.
  * Rejected B -- haiku-rule line: funny and fresh, but
    it invites replies -- the argument survives as a
    game instead of dying. Weak cold-stop (criterion 1).
  * Rejected C -- resubmit v2 verbatim: wastes the
    final revision. "Can see" is strictly weaker than
    "has read": a threat of exposure stops fewer thumbs
    than exposure already completed.

Wording locks: the mum must arrive in the first clause
or the stop comes too late; "read everything" must
precede "already typing...", because the dread only
works once the reader knows she already holds the full
history; the line ends mid-threat on "typing..." so the
silence after it is the joke completing itself; no plea
for calm, no filler, the joke lands unexplained.
"""

import os

ENTRY = (
    "I've added my mum to this chat. "
    "She's read everything — and she's already typing..."
)

MAX_CHARS = 280
MAX_WORDS = 25
MUM_HOOK = "I've added my mum to this chat."
HISTORY_CLAIM = "read everything"
PUNCHLINE = "already typing..."
FILLER_WORDS = ("please", "calm", "sorry")


def check_entry(text):
    """Re-check the gate and each brief criterion in code."""
    assert 1 <= len(text) <= MAX_CHARS, len(text)
    assert len(text.split()) <= MAX_WORDS, len(text.split())
    assert "\n" not in text and text.strip() == text
    assert text.encode("utf-8").decode("utf-8") == text
    # Criterion 1: the cold stop opens the message --
    # mum arrives in clause one.
    assert text.startswith(MUM_HOOK)
    # Criteria 1+3 ordering: completed exposure ("read
    # everything", past tense) before the typing threat,
    # or the punchline has no teeth.
    assert text.index(HISTORY_CLAIM) < text.index(PUNCHLINE)
    # Criteria 2+5: the line ends on the punchline
    # itself, after the em-dash beat of silence.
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
    # Second-pass hardening (added after a full local
    # run): the em dash is the line's one held breath,
    # so it appears exactly once and sits between the
    # completed reading and the typing threat; the
    # past-tense claim "read everything" also appears
    # once, because repeating it would turn dread into
    # explanation. The word budget is locked at the
    # shipped 15, not merely under the 25 cap, so a
    # future edit cannot quietly spend the punch.
    assert text.count("—") == 1, text
    assert text.count("read everything") == 1, text
    assert text.index("read everything") < text.index("—")
    assert text.index("—") < text.index("already typing...")
    assert len(text.split()) == 15, len(text.split())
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
    print(checked)


if __name__ == "__main__":
    main()
