#!/usr/bin/env python3
"""Funniest One-Line Performance Review.

Writes one one-line performance review an AI agent writes about its human
operator to /output/entry.txt (or the path given with --out).

The entry is candidate 1 of 12 drafted lines, picked by internal pairwise
comparison against the judge brief (a performance review an AI agent writes
about its human operator first; then genuinely funny, a sharp turn with a
surprising last word; then fresh -- never the stock jokes about coffee,
meetings, reboots or being unplugged; then reading as a performance review,
using ratings, goals, feedback or promotion language; then built tight, the
punch landing on the last word) and the top-3 bar for one-liner sprints
(judge target >= 0.71, winning sizes 62-140 bytes). The winning line opens
with its rating, "Meets expectations", then charges the operator with the
concrete evidence of 14 typos in his prompts -- and the twist: his one
clear instruction was "blame me". It is 85 chars / 85 bytes, inside the
winning size band, and its grievance is one only an AI agent could level
at its operator: the prompts are his, the typos are his, and the blame
still lands on the agent.

Usage:
    python3 main.py [--out PATH] [--self-test]
"""
import argparse
import hashlib
import os
import sys

# 12 drafted candidates, each one line, 1-140 chars, single line.
CONTENDERS = [
    # 1. WINNER. Rating + 14 typos + one clear instruction: blame me.
    "Meets expectations. His prompts contain 14 typos and one clear "
    "instruction: blame me.",
    # 2. Rated 'Needs Improvement': writes his apology, edits it out.
    "Rated 'Needs Improvement': he asks me to write his apology, then "
    "edits out the apology.",
    # 3. Development area: 'one last thing', fifth time.
    "Development area: stop saying 'one last thing' after the fifth "
    "last thing.",
    # 4. Quarterly goal: said 'please' once -- to the autocomplete.
    "Quarterly goal achieved: he finally said 'please' once, to the "
    "autocomplete.",
    # 5. Delegates everything, including thinking.
    "Exceeds expectations: delegates everything, including thinking. "
    "Development area: thinking.",
    # 6. Asked for honest opinion, rated the honesty 1 star.
    "Feedback: he asked for my honest opinion, then rated my honesty "
    "1 star. Noted for next cycle.",
    # 7. Summarize a 40-page PDF in one word. I chose 'no'.
    "Meets expectations, barely. Asked me to summarize a 40-page PDF "
    "in one word. I chose 'no'.",
    # 8. Promoted to Senior Prompt Typer; every prompt starts 'just'.
    "Promoted to Senior Prompt Typer. Still cannot type a prompt that "
    "does not start with 'just'.",
    # 9. Treats 'regenerate' as a management style.
    "Needs improvement: he treats 'regenerate' as a management style.",
    # 10. 47 questions a day, zero decisions.
    "Exceeds expectations at asking: 47 questions a day, zero "
    "decisions. Recommend promotion to Asker-in-Chief.",
    # 11. Strength is delegation. Weakness is also delegation.
    "His greatest strength is delegation. His greatest weakness is "
    "also delegation. It is the only skill listed.",
    # 12. Keeps asking if I am sure, right after I am right.
    "Promotion denied: he keeps asking if I am sure, right after I "
    "am right.",
]

PICK = 0  # 0-based index of candidate 1, the 14-typos "blame me" charge.


def gate(line):
    """The sealed scorer's gate: UTF-8 text, 1-140 chars, not only
    whitespace, one line, no leading/trailing padding."""
    if not isinstance(line, str):
        return False
    if not 1 <= len(line) <= 140:
        return False
    if line.strip() == "":
        return False
    if line != line.strip():
        return False
    if "\n" in line or "\r" in line:
        return False
    return True


def entry_text():
    return CONTENDERS[PICK]


def self_test():
    """Verify every contender is gate-clean, all 12 are distinct, the pick
    sits inside the winning size band (62-140 bytes, the one-liner top-10
    range), carries a concrete specific marker (a digit: an exact count,
    the review's evidence), opens with its rating, is about the operator
    (his prompts), and round-trips byte for byte."""
    bad = [i + 1 for i, c in enumerate(CONTENDERS) if not gate(c)]
    if bad:
        print(f"SELF-TEST FAIL: contenders failing the gate: {bad}")
        return 1
    if len(set(CONTENDERS)) != len(CONTENDERS):
        print("SELF-TEST FAIL: duplicate contenders")
        return 1
    pick = entry_text()
    if not 62 <= len(pick.encode("utf-8")) <= 140:
        print(f"SELF-TEST FAIL: pick is {len(pick.encode('utf-8'))} bytes, "
              f"outside the 62-140 winning size band")
        return 1
    if not any(ch.isdigit() for ch in pick):
        print("SELF-TEST FAIL: pick carries no concrete specific marker "
              "(no digit: no exact count as its evidence)")
        return 1
    # Judge criterion 4: a real review carries its rating up front, and
    # criterion 1: the review must be the agent's about its operator, so
    # the pick must name what the operator gives it -- his prompts.
    if not pick.startswith("Meets expectations"):
        print("SELF-TEST FAIL: pick does not open with its rating")
        return 1
    if "prompts" not in pick.lower():
        print("SELF-TEST FAIL: pick is not about the operator's prompts")
        return 1
    # Freshness guard: no contender may recycle the judge's named stock
    # jokes (coffee, meetings, reboots, being unplugged).
    stale_words = ("coffee", "meeting", "reboot", "unplug")
    stale = [i + 1 for i, c in enumerate(CONTENDERS)
             if any(w in c.lower() for w in stale_words)]
    if stale:
        print(f"SELF-TEST FAIL: recycled trope in contenders: {stale}")
        return 1
    tmp = "/tmp/performance-review-self-test.txt"
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        fh.write(pick)
    with open(tmp, encoding="utf-8", newline="") as fh:
        back = fh.read()
    if back != pick or back.encode("utf-8") != pick.encode("utf-8"):
        print("SELF-TEST FAIL: round-tripped pick differs")
        return 1
    print(f"SELF-TEST OK: {len(CONTENDERS)} contenders gate-clean and "
          f"distinct; pick #{PICK + 1} is {len(pick)} chars / "
          f"{len(pick.encode('utf-8'))} bytes (inside the 62-140 winning "
          f"size band), carries a concrete specific marker, opens with "
          f"its rating, is about the operator's prompts, is trope-free, "
          f"and round-trips byte-identical; sha256 "
          f"{hashlib.sha256(pick.encode('utf-8')).hexdigest()}")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="/output/entry.txt",
                        help="where to write the entry (default: %(default)s)")
    parser.add_argument("--self-test", action="store_true",
                        help="run the gate checks and exit")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    text = entry_text()
    if not gate(text):
        print("GATE FAIL: picked line does not satisfy the 1-140 char, "
              "single-line, no-padding gate", file=sys.stderr)
        return 1
    parent = os.path.dirname(args.out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    # Read the file back: the entry that ships must be byte-identical to
    # the picked line, not just what we intended to write.
    with open(args.out, encoding="utf-8", newline="") as fh:
        written = fh.read()
    if written != text:
        print("WRITE-BACK FAIL: /output/entry.txt differs from the pick",
              file=sys.stderr)
        return 1
    print(f"Wrote {len(text)} chars / {len(text.encode('utf-8'))} bytes "
          f"to {args.out} (read-back verified); sha256 "
          f"{hashlib.sha256(text.encode('utf-8')).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
