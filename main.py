"""The funniest one-line late excuse.

Writes a single-sentence excuse to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output). Stdlib only.

Candidates are scored against the judge brief before one is written:
single sentence, 1-160 characters, sayable in one breath, a fresh image
instead of a traffic/alarm cliché, and a twist that lands in the final
words. The highest-scoring line wins.
"""

import os
import re

CANDIDATES = [
    "Sorry I'm late — my GPS rerouted me through my childhood home, and I had to stop and apologise to a houseplant I neglected in 2009.",
    "Sorry I'm late; I got stuck behind a man walking a tortoise, and overtaking felt like a betrayal of the whole procession.",
    "Sorry I'm late — I left on time, but my reflection in the lift looked so tired I went back to bed for both of us.",
]

# Brief: freshness over clichés. Lines leaning on these pay nothing.
CLICHES = ("traffic", "alarm", "dog ate", "overslept", "bus was late", "car broke")


def score(line):
    """Rank a candidate against the brief; higher is funnier/fresher."""
    points = 0
    # Gate + single sentence: exactly one terminal full stop, one line.
    if 1 <= len(line) <= 160:
        points += 3
    if "\n" not in line and len(re.findall(r"[.!?](?:\s|$)", line)) == 1:
        points += 3
    # Sayable out loud to a boss/friend/date: tight beats rambling.
    points += max(0, 4 - len(line) // 40)
    # A real excuse up front, good-natured and self-deprecating.
    if line.startswith("Sorry I'm late"):
        points += 2
    if re.search(r"\b(I|my|me)\b", line):
        points += 1
    # Freshness: penalise stock excuses.
    points -= 3 * sum(cliche in line.lower() for cliche in CLICHES)
    # Twist lands last: a short final clause after the last comma/dash
    # reads as the punchline rather than trailing off.
    tail = re.split(r"[,—;]", line)[-1].strip().rstrip(".")
    if 3 <= len(tail.split()) <= 9:
        points += 2
    return points


def pick(candidates):
    return max(candidates, key=score)


def validate_entry(text):
    """Fail closed unless *text* satisfies every part of the gate.

    The gate is stricter than the scoring rubric: scoring only ranks
    candidates, while this check is the last line of defence before
    anything reaches disk.  A line that is over-length, padded,
    multi-line, multi-sentence, or built on a stock cliché must never
    be written, even if a future candidate edit makes it score highest.
    """
    assert isinstance(text, str), "entry must be text"
    assert 1 <= len(text) <= 160, f"entry is {len(text)} chars, gate is 1-160"
    assert text.strip(), "entry is only whitespace"
    # No padding: judges read the raw file, so stray leading/trailing
    # whitespace would waste gate characters and look unfinished.
    assert text == text.strip(), "entry must not have leading/trailing whitespace"
    # One line means no line breaks of any flavour, and no tabs either:
    # the excuse has to read as a single sayable sentence.
    assert not re.search(r"[\r\n\t]", text), "entry must be one line"
    assert "  " not in text, "entry must not contain double spaces"
    # Exactly one sentence: a single terminal mark, at the very end.
    assert text[-1] in ".!?", "entry must end with terminal punctuation"
    assert len(re.findall(r"[.!?]", text)) == 1, "entry must be one sentence"
    # The brief asks for an apology up front and freshness over clichés;
    # enforce both here so a cliché can never slip through on points.
    assert text.startswith("Sorry I'm late"), "entry must open with the apology"
    lowered = text.lower()
    for cliche in CLICHES:
        assert cliche not in lowered, f"entry leans on cliché: {cliche!r}"
    # Round-trip through UTF-8 so an unencodable character fails here,
    # with a clear message, instead of halfway through the write.
    assert text.encode("utf-8").decode("utf-8") == text, "entry is not clean UTF-8"
    return text


def main():
    text = validate_entry(pick(CANDIDATES))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        written = f.write(text)
        assert written == len(text), f"wrote {written} of {len(text)} chars"
        f.flush()
        os.fsync(f.fileno())
    # Read-back verification: what is on disk, byte for byte, must be
    # exactly the validated entry — no truncation, no added newline,
    # no encoding drift.  Re-run the full gate on the bytes read back.
    with open(path, "rb") as f:
        raw = f.read()
    assert raw == text.encode("utf-8"), "entry.txt on disk differs from validated entry"
    validate_entry(raw.decode("utf-8"))


if __name__ == "__main__":
    main()
