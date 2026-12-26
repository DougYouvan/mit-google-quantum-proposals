# The Flight of 52

Douglas C. Youvan's drawing turns 49,152 archived calibration shots from IBM Kingston into cubic Bézier curves. The large blue shape belongs to qubit 52. It accounts for 2,241 of the 3,528 single-bit mismatches, giving it 63.52% of the colored and black fields' total area before overlaps and outlines.

![The Flight of 52, with a large blue field surrounded by smaller colored fields, black curves, stars and dots](The_Flight_of_52.svg)

## Reproduce the drawing

Use Python 3.9 or later with the standard library. From this directory, run

```sh
python3 kingston.py
```

Keep `calibration.csv` beside the script. Rendering runs offline without installing packages, providing credentials or using quantum hardware. The script creates or updates `rendered/` beside the source files.

Open `rendered/The_Flight_of_52.html` locally and select a mark to see the measurements behind it. **Compare** shows the two blocks at the same scale. **Zero errors** replaces each measured word with its prepared word, leaving a blank sheet. The script also writes all four SVGs, a copy of the CSV and a `mark_ledger.json` file with counts and geometry.

| Output | Shots | Mismatches | Marks |
| --- | ---: | ---: | ---: |
| `The_Flight_of_52.svg` | 49,152 | 3,566 | 91 |
| `Block_1.svg` | 24,576 | 1,845 | 69 |
| `Block_2.svg` | 24,576 | 1,721 | 72 |
| `Zero_error_control.svg` | 49,152 | 0 | 0 |

The script checks the counts, field areas, independence from row order and blank control. To compare your pooled SVG with the included example byte for byte, run

```sh
python3 -c "from pathlib import Path; p = Path('The_Flight_of_52.svg'); print(p.read_bytes() == (Path('rendered') / p).read_bytes())"
```

The comparison returned `True` with CPython 3.12.16.

## How the counts become marks

Each of the twelve fields represents one qubit. Eight counts, one per prepared word, determine points around its contour in Gray code order. Neighboring points set the Bézier handles. The imbalance between changes from 0 to 1 and from 1 to 0 steers the hue. For qubit 52 those counts are 23 and 2,218.

The pooled drawing has 38 multi-bit mismatches. A transition that occurs once in a group gets a star. A repeated transition gets one dot per occurrence. The connecting strokes and inner details reuse measurements. To recover the mismatch total, sum each mark's `count` once within one view of the ledger, treating a missing count as zero.

## Source and scope

`kingston.py`, `calibration.csv` and the example SVG are preserved from Youvan's `The_Flight_of_52_Edition.zip`. The edition credits the calibration table to `Kingston_Four_Groups_Results.zip` and dates the measurements to 24 December 2026. It includes four groups, two schedule blocks, eight prepared words and eight measured words, for 512 rows. Each preparation has 768 shots per group per block. The script uses the integer counts.

Words read left to right as `c2 c1 c0`. The physical qubits in `c0, c1, c2` order are G1 (141, 140, 142), G2 (3, 2, 4), G3 (51, 50, 52) and G4 (105, 104, 106).

These counts come from one run and retain no shot order. Both state preparation and readout can contribute to mismatches. The drawing rules were chosen after viewing the data. Positions in the drawing reflect those rules and do not show the chip layout.
