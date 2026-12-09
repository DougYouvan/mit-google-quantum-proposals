#!/usr/bin/env python3
"""Proposal 2. Verify all 81 qutrit gate swaps using exact modular arithmetic.

Run with Python 3.8+ and no dependencies.
  python verify_qutrit.py                 # verify and summarize
  python verify_qutrit.py --csv           # emit a CSV answer key to stdout
  python verify_qutrit.py --check AI.csv  # score a submitted witness file

The file to score must have columns a,b,c,d,k,correction (extra columns ignored).
All values are integers in {0,1,2}. Include each ordered pair exactly once.
k is the phase exponent of VU relative to UV. Apply omega**correction
on control 1 to restore equality. Products act right to left.
"""
import argparse
import csv
import sys
from collections import Counter
from itertools import product

TRITS = range(3)
KEYS = tuple(product(TRITS, repeat=4))
FIELDS = ["a", "b", "c", "d", "k", "correction"]


def gate(x, z, state):
    """X**x Z**z acting on omega**phase |j>."""
    j, phase = state
    return (j + x) % 3, (phase + z*j) % 3


def verify(a, b, c, d):
    """Check each basis column independently before using the formula."""
    phases = set()
    for j in TRITS:
        uv = gate(a, b, gate(c, d, (j, 0)))
        vu = gate(c, d, gate(a, b, (j, 0)))
        if uv[0] != vu[0]:
            raise ArithmeticError("Output basis labels differ")
        phases.add((vu[1] - uv[1]) % 3)
    if len(phases) != 1:
        raise ArithmeticError("Relative phase depends on the input")
    k = phases.pop()
    if k != (a*d - b*c) % 3:
        raise ArithmeticError("Basis check and determinant disagree")
    correction = (-k) % 3
    for j in TRITS:
        out, phase = gate(c, d, gate(a, b, (j, 0)))
        if (out, (phase + correction) % 3) != gate(a, b, gate(c, d, (j, 0))):
            raise ArithmeticError("Phase correction failed")
    return k, correction


def score(path, answers):
    seen = set()
    errors = []
    with open(path, encoding="utf-8-sig", newline="") as src:
        rows = csv.DictReader(src)
        header = rows.fieldnames or []
        if not set(FIELDS) <= set(header) or len(header) != len(set(header)):
            raise ValueError("Use unique column names including " + ",".join(FIELDS))
        for row in rows:
            if None in row or any(row[f] not in {"0", "1", "2"} for f in FIELDS):
                raise ValueError(f"Bad row or non-trit at line {rows.line_num}")
            values = tuple(int(row[f]) for f in FIELDS)
            key = values[:4]
            if key in seen:
                raise ValueError(f"Repeated input {key}")
            seen.add(key)
            if values[4:] != answers[key]:
                errors.append(key)
    if len(seen) != len(answers):
        raise ValueError(f"Expected 81 distinct inputs, received {len(seen)}")
    print(f"Correct phase and correction: {81-len(errors)}/81")
    if errors:
        print("First incorrect input:", errors[0])
    return int(bool(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    opts = parser.add_mutually_exclusive_group()
    opts.add_argument("--csv", action="store_true")
    opts.add_argument("--check", metavar="FILE")
    args = parser.parse_args()
    answers = {key: verify(*key) for key in KEYS}
    counts = Counter(k for k, _ in answers.values())
    if counts != {0: 33, 1: 24, 2: 24}:
        raise ArithmeticError("Unexpected phase counts")
    if args.check:
        try:
            return score(args.check, answers)
        except (ValueError, csv.Error, OSError) as err:
            parser.error(str(err))
    if args.csv:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(FIELDS)
        for key, value in answers.items():
            writer.writerow(key + value)
    else:
        print("81/81 ordered pairs verified on all three qutrit basis states.")
        print("Exact equality: 33. Relative phase +120 degrees: 24, -120 degrees: 24.")
        print("All 81 corrected swaps preserve the controlled operation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
