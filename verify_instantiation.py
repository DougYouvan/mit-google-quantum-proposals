#!/usr/bin/env python3
"""Proposal 3. Four-qubit record test, exact classical calculation (Python 3.8+).

python verify_instantiation.py
python verify_instantiation.py --csv > instantiation_predictions.csv
python verify_instantiation.py --p 1/3
python verify_instantiation.py --p 0.13 --csv

No dependencies. All matrix entries are rational for this protocol. A sparse
matrix maps (row_bit_tuple, column_bit_tuple) to a rational number.
The corrupting bit and the raw second record are unavailable to the decoder.
"""
import argparse
import csv
import sys
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, product

BITS = (0, 1)
ORDER = ("m", "t", "R", "A")  # t is the delivered second record
SUBSETS = tuple(s for n in (1, 2, 3) for s in combinations(range(4), n))


def check(test, msg):
    if not test:
        raise ArithmeticError(msg)


def clean(matrix):
    return {key: val for key, val in matrix.items() if val}


def trace_outside(matrix, keep):
    """Discard all coordinates outside keep by a partial trace."""
    out = defaultdict(Q)
    for (r, c), val in matrix.items():
        if all(r[i] == c[i] for i in range(len(r)) if i not in keep):
            key = tuple(r[i] for i in keep), tuple(c[i] for i in keep)
            out[key] += val
    return clean(out)


def cnot(matrix, control, target):
    def flip(bits):
        row = list(bits)
        row[target] ^= row[control]
        return tuple(row)
    return {(flip(r), flip(c)): val for (r, c), val in matrix.items()}


def prepare():
    """Bell pair RS with A and B blank, then fan out S to both blanks."""
    rows = [(b, b, 0, 0) for b in BITS]  # R,S,A,B
    bell = {(r, c): Q(1, 2) for r, c in product(rows, repeat=2)}
    return cnot(cnot(bell, 1, 2), 1, 3)


def measure(ghz, p):
    """Measure S and B in X. Keep m, t = n XOR error, R, A in this order."""
    result = defaultdict(Q)
    for m, n, error in product(BITS, repeat=3):
        t = n ^ error
        weight = p if error else 1 - p
        for (r, c), val in ghz.items():
            # Each of the two X projectors contributes a sign and a factor 1/2.
            exponent = m * (r[1] + c[1]) + n * (r[3] + c[3])
            row, col = (m, t, r[0], r[2]), (m, t, c[0], c[2])
            result[row, col] += weight * val * (-1)**exponent / 4
    return clean(result)


def decode(joint):
    """Apply Z to A for odd delivered parity, then discard both records."""
    def sign(bits):
        m, t, _, a = bits
        return (-1)**((m ^ t) * a)
    fixed = {(r, c): sign(r) * sign(c) * v for (r, c), v in joint.items()}
    return trace_outside(fixed, (2, 3))


def pauli(matrix, word):
    """Exact signed expectations for I, X, Z and paired Y factors."""
    check(word.count("Y") % 2 == 0, "Odd number of Y factors")
    result = Q(0)
    for (r, c), val in matrix.items():
        target = tuple(b ^ int(g in "XY") for b, g in zip(r, word))
        if target == c:
            negative = word.count("Y") // 2 + sum(
                b for b, g in zip(r, word) if g in "YZ")
            result += val * (-1)**negative
    return result


def bell_overlap(matrix, sign):
    return sum(matrix.get(((i, i), (j, j)), Q(0)) * sign**(i+j)
               for i, j in product(BITS, repeat=2)) / 2


def run(p, baseline):
    joint = measure(prepare(), p)
    check(pauli(joint, "IIII") == 1, "Trace error")
    for subset in SUBSETS:
        check(trace_outside(joint, subset) == trace_outside(baseline, subset),
              "Changed marginal " + str(tuple(ORDER[i] for i in subset)))
    witness = pauli(joint, "ZZXX")  # classical record signs times X_R X_A
    out = decode(joint)
    xx, yy, zz = (pauli(out, w) for w in ("XX", "YY", "ZZ"))
    fp, fm = (bell_overlap(out, s) for s in (1, -1))
    check((xx, yy, zz) == (1-2*p, 2*p-1, 1), "Unexpected correlators")
    check(witness == xx, "Record witness and corrected XX disagree")
    check(fp == (1+xx-yy+zz)/4 == 1-p and fm == p, "Bell overlap error")
    return (p, witness, xx, yy, zz, fp, fm, max(fp, fm), len(SUBSETS))


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--csv", action="store_true", help="print exact rational values")
    parser.add_argument("--p", type=Q, help="one flip probability, e.g. 1/3 or 0.25")
    args = parser.parse_args()
    if args.p is not None and not 0 <= args.p <= 1:
        parser.error("p must be in [0, 1]")
    probs = [args.p] if args.p is not None else [Q(i, 4) for i in range(5)]
    baseline = measure(prepare(), Q(0))
    rows = [run(p, baseline) for p in probs]
    header = ("p_flip", "record_XX", "XX", "YY", "ZZ", "F_Phi_plus",
              "F_Phi_minus", "best_fixed_sign_F", "unchanged_marginals")
    if args.csv:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    else:
        print("Ideal predictions. No hardware observations.")
        print("p    record_XX    XX    YY    ZZ    F+    F-    best sign    unchanged")
        for row in rows:
            print("    ".join(map(str, row)))
        print("All checks passed. Each proper marginal agrees with the p=0 baseline.")


if __name__ == "__main__":
    main()
