#!/usr/bin/env python3
"""Run python3 verify.py with Python 3.10+ and the standard library.

Recompute the walk and ranking results from the saved four-circuit CSV.
Compare both pages' embedded data without executing JavaScript. This offline,
read-only check covers numerical inputs and results. Rendering and physical
interpretation are outside its scope.
"""

import csv
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEP = {"00": (1, 0), "11": (-1, 0), "10": (0, 1), "01": (0, -1)}
# Counts in STEP order, Q106 ones, family size, inclusive mixture rank.
EXPECTED = {
    79:  ((178, 195, 7, 4), 380, 330, 38),
    83:  ((182, 189, 9, 4), 379, 715, 596),
    153: ((185, 185, 7, 7), 0, 3432, 748),
    165: ((192, 177, 10, 5), 0, 3003, 11),
}


def check(label, got, expected):
    if got != expected:
        raise ValueError(f"{label} expected {expected!r}, found {got!r}")


def read_records():
    """Keep each circuit in returned shot order. Pair order is Q105, Q104."""
    records = {i: [] for i in EXPECTED}
    ones = Counter()
    with (ROOT / "data" / "Bell_XXY.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = csv.reader(f, strict=True)
        header = ("original_circuit_index shot_number arm prepared_pair pair_basis "
                  "q106_basis phase_start_q106_deg block delay_us q105 q104 q106 "
                  "match_105_104").split()
        check("CSV header", next(rows, None), header)
        for row in rows:
            label = f"CSV line {rows.line_num}"
            check(label + " width", len(row), len(header))
            index = int(row[0])
            if index not in records:
                raise ValueError(f"{label} unknown circuit {index}")
            phase, block = ("270", "2") if index in (79, 83) else ("90", "4")
            check(label, row[1:9], [str(len(records[index]) + 1), "Bell", "prep_Bell",
                                   "XX", "Y", phase, block, "0"])
            a, b, c, match = row[9:]
            if not {a, b, c} <= {"0", "1"}:
                raise ValueError(f"{label} invalid bit")
            check(label + " match", match, str(int(a == b)))
            records[index].append(a + b)
            ones[index] += int(c)
    for i, w in records.items():
        check(f"{i} pair counts", tuple(w.count(s) for s in STEP), EXPECTED[i][0])
        check(f"{i} Q106 ones", ones[i], EXPECTED[i][1])
    return {i: tuple(w) for i, w in records.items()}


def read_gallery(records):
    def extract(name, pattern):
        matches = re.findall(pattern, (ROOT / name).read_text(encoding="utf-8"))
        check(name + " embedded dataset count", len(matches), 1)
        return matches[0]

    bits = extract("Fourteen_Turns.html", r'const\s+raw\s*=\s*"([01]+)"\.match\(/\.\./g\);')
    raw, subset = extract("Bezier_Miro_Doodles.html",
                          r"const\s+raw\s*=\s*(\[[^;]*?\]),\s*subset\s*=\s*(\[[^;]*\]);")
    check("153 embedded bit length", len(bits), 768)
    for i, data in ((153, re.findall("..", bits)), (165, json.loads(raw))):
        check(f"{i} embedded pairs", isinstance(data, list), True)
        check(f"{i} embedded length", len(data), 384)
        for shot, (got, pair) in enumerate(zip(data, records[i]), 1):
            check(f"{i} embedded shot {shot}", got, pair)
    rows = json.loads(subset)
    check("165 gallery is an array", isinstance(rows, list), True)
    check("165 gallery size", len(rows), 484)
    return rows


def candidates(w, turns):
    """Fix every agreement and choose the north steps among disagreements."""
    for north in combinations(turns, w.count("10")):
        v = list(w)
        for i in turns:
            v[i] = "10" if i in north else "01"
        yield tuple(v)


def words(w, k):
    """Count overlapping k-shot words, with no wrap at record boundaries."""
    return Counter(w[i:i+k] for i in range(len(w) - k + 1))


def scores(train, family, turns, m):
    """Order-m add-one transition model, normalized within the target family."""
    counts = Counter()
    for w in train:
        counts.update(words(w, m + 1))
    prefixes = Counter()
    for word, count in counts.items():
        prefixes[word[:-1]] += count
    # Only factors whose window intersects a turn can vary across candidates.
    ends = sorted({i + k for i in turns for k in range(m + 1) if m <= i + k < 384})
    weights = []
    for v in family:
        num = den = 1
        for j in ends:
            num *= counts[v[j-m:j+1]] + 1
            den *= prefixes[v[j-m:j]] + 4
        weights.append(Fraction(num, den))
    total = sum(weights)
    return [q / total for q in weights]


def ranks(records, target, family, turns):
    train = [w for i, w in records.items() if i != target]
    columns = [scores(train, family, turns, m) for m in range(1, 5)]
    mixture = [sum(row) / 4 for row in zip(*columns)]
    # Overwrite earlier ties so every tied score receives the last rank.
    rank = {q: i for i, q in enumerate(sorted(mixture, reverse=True), 1)}
    return {v: rank[q] for v, q in zip(family, mixture)}


def walk(w):
    x = y = area = 0
    heights = []
    for s in w:
        dx, dy = STEP[s]
        area += x * dy
        x += dx
        y += dy
        heights.append(y)
    # For an open path, include the straight segment back to the origin.
    return (x, y), area - x * y / 2, heights


def exchange(w, a, b):
    v = list(w)
    v[a-1], v[b-1] = v[b-1], v[a-1]  # Shot numbers start at one.
    return tuple(v)


def check_153(w, family, pairs, triples):
    end, area, h = walk(w)
    check("153 walk", (end, area, sum(h)), ((0, 0), 12, 409))
    check("153 two exchanges and reversal", [walk(v)[1] for v in
          (exchange(w, 13, 44), exchange(w, 13, 115), w[::-1])], [0, -12, -12])
    areas = Counter(walk(v)[1] for v in family)
    tail = sum(n for a, n in areas.items() if abs(a) >= 12)
    check("153 area counts", (areas[12], areas[0], tail), (89, 124, 2314))
    check("153 adjacent and triple matches", (len(pairs), len(triples)), (165, 9))
    matching_area = [v for v in triples if walk(v)[1] == area]
    check("153 triples and area identify only the measured path", matching_area == [w], True)
    check("153 blue run", Counter(w[185:266]), {"00": 49, "11": 32})
    print("    153 closes at (0, 0). Area +12, height sum 409. Exchanges give 0 and -12.")
    print("    89 with +12, 124 with zero, 2,314 with |area| >= 12.")
    print("    165 adjacent matches, 9 triple matches, 1 matching triples and area.")


def check_165(w, turns, pairs, triples, rank, gallery):
    twin = exchange(w, 25, 155)
    check("165 shots 25 and 155", (w[24], w[154]), ("01", "10"))
    check("165 adjacent matches", len(pairs), 484)
    check("165 only triple matches are measured and twin", set(triples) == {w, twin}, True)
    check("165 twin rank", rank[twin], 23)
    for v in (w, twin):
        check("165 yellow run", Counter(v[128:154]), {"00": 13, "11": 13})
        check("165 blue run", Counter(v[155:227]), {"00": 37, "11": 35})
    h, t = walk(w)[2], walk(twin)[2]
    check("165 height sums", (sum(h), sum(t)), (1351, 1611))
    gap = [b - a for a, b in zip(h, t)]
    check("165 gap at shots 25 through 154", gap == [0]*24 + [2]*130 + [0]*230, True)
    sums = Counter()
    for j, v in enumerate(sorted(pairs, key=rank.get)):
        _, area, heights = walk(v)
        sums[sum(heights)] += 1
        expected = dict(r=rank[v], u="".join("N" if v[i] == "10" else "S" for i in turns),
                        same2=True, same3=v in triples, a=area, h=sum(heights),
                        sites=" ".join(str(i+1) for i in turns if v[i] != w[i]))
        # JSON comparison also distinguishes Boolean flags from the numbers 0 and 1.
        check(f"165 gallery row {j+1}", json.dumps(gallery[j], sort_keys=True),
              json.dumps(expected, sort_keys=True))
    check("165 unique height sums", (sums[1351], list(sums.values()).count(1)), (1, 252))
    print("    484 adjacent matches, 2 triple matches. Ranks 11 and 23 (swap 25 and 155).")
    print("    Yellow 129-154 has 13/13, blue 156-227 has 37/35 (00/11).")
    print("    Height sums 1,351 and 1,611. Gap +2 at shots 25-154, total 260.")
    print("    252 unique height sums, including 1,351. All 484 gallery rows match.")


def main():
    records = read_records()
    gallery = read_gallery(records)
    print("Both HTML records match the CSV. Counts in order 00, 11, 10, 01.")
    for i, w in records.items():
        turns = [j for j, s in enumerate(w) if s in ("10", "01")]
        family = list(candidates(w, turns))
        check(f"{i} assignments", len(family), EXPECTED[i][2])
        rank = ranks(records, i, family, turns)
        check(f"{i} measured rank", rank[w], EXPECTED[i][3])
        counts = tuple(w.count(s) for s in STEP)
        print(f"{i:3}  {counts}  measured rank {rank[w]:,} / {len(family):,} including ties")
        if i in (153, 165):
            p, t = words(w, 2), words(w, 3)
            pairs = [v for v in family if words(v, 2) == p]
            triples = [v for v in family if words(v, 3) == t]
            if i == 153:
                check_153(w, family, pairs, triples)
            else:
                check_165(w, turns, pairs, triples, rank, gallery)
    print("PASS")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error, RecursionError) as error:
        sys.exit(f"FAIL - {error}")
