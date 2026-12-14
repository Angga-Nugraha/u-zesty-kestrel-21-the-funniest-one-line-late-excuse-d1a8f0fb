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


def main():
    text = pick(CANDIDATES)
    # Gate self-check: 1-160 chars, not only whitespace, single line.
    assert 1 <= len(text) <= 160, f"entry is {len(text)} chars"
    assert text.strip(), "entry is only whitespace"
    assert "\n" not in text, "entry must be one line"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    main()
