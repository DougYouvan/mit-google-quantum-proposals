# Bézier-Miró Doodles

**Douglas C. Youvan** · Software companion to *Quantum Instantiation Through Quantum Errors: Bézier-Miró Doodles*

[Download the software and data (ZIP)](https://github.com/DougYouvan/mit-google-quantum-proposals/raw/refs/heads/main/miro-doodles/Miro_Doodles.zip)

**Where did the yellow leaf go?** In the drawing on the left, a larger blue leaf almost covers it. Exchange two readings in the same record and the yellow leaf comes into view. Both drawings use exactly the same number of blue, red and yellow leaves.

![Circuit 165. The drawing on the left nearly hides a yellow leaf under blue. On the right, exchanging two readings exposes it.](comparison.svg)

## Open the drawings

1. Download the ZIP above. On Windows, right-click the ZIP and select **Extract All**. Open the extracted `miro-doodles` folder.
2. Double-click **Bezier_Miro_Doodles.html**. Select **Lift the blue leaf**, then **Yellow alone**. Return to **Whole drawing** to explore the other arrangements and save a pair as SVG.
3. Open **Fourteen_Turns.html** to animate a second record. Select **Replay**, drag the shot slider or switch to the grid to see the walk beneath the curves. Export the current drawing or its shot table.

Both pages work offline in a modern browser. The measurements are embedded. No IBM account, API key, hardware time or package installation is needed to view them.

## What moves the pen?

[The archived table](data/Bell_XXY.csv) contains 384 shots apiece for circuits 79, 83, 153 and 165 on IBM Kingston. Each trial prepared a Bell pair and measured qubits 105 and 104 in the X basis. The pen reads the pair in that order. The third measurement, qubit 106 in the Y basis, remains in the table. The drawings use only the first two bits.

| Pair | Step | Effect on the drawing |
| --- | --- | --- |
| 00 | East | Counts toward blue |
| 11 | West | Counts toward red |
| 10 | North | Marks a turn |
| 01 | South | Marks a turn in the opposite direction |

Between turns, more east steps give a blue leaf and more west steps give a red one. A nonempty tie gives yellow. The number, range and changes of direction of the steps shape the curves. The drawing wraps the last interval around to the first turn. The palette, projection and drawing rules are artistic choices. Once fixed, they use the recorded sequence without a random seed.

In circuit 165 the yellow interval covers shots **129–154**, with 13 east and 13 west. The blue interval covers **156–227**, with 37 east and 35 west. Exchanging shots **25 and 155** raises the walk by two steps from shot 25 through 154. The leaves shift relative to one another even though all counts of individual outcomes, adjacent pairs and consecutive triples stay the same.

The left picture uses the returned shot order. The right picture is a constructed comparison. Shot numbers start at one. Each shot is a separate trial, and the file supplies no individual timestamps. The line connects trials by a drawing rule. The comparison shows what ordered data can reveal beyond short counts. It does not establish a physical memory effect or a particular cause of noise.

## Reproduce the drawings and checks

Run either command from this folder. Each uses only its own runtime and standard library.

| Command | Result |
| --- | --- |
| `node render.cjs` | With Node.js 18 or later, writes four measured SVGs, the constructed exchange and the comparison above to `rendered/`. [curves.cjs](curves.cjs) contains the pen rules. |
| `python verify.py` | With Python 3.10 or later, compares both pages with the CSV, enumerates the alternatives, checks all 484 gallery entries and prints `PASS` on success. On Windows try `py -3 verify.py`. |

The verifier fixes each agreement and the positions of all disagreements. It reallocates the north and south steps while keeping their totals. For circuit 165, ten north steps among fifteen disagreements give **3,003** arrangements. Of these, 484 match the recorded adjacent-pair counts. Only the record itself and the two-shot exchange also match all three-shot counts. These counts use overlapping windows without wrapping at the ends.

To reproduce the ranks, [verify.py](verify.py) trains four transition models on the other three records, using contexts of one to four shots and add-one smoothing. It normalizes each model over the candidate arrangements and averages the four probabilities. Ties receive the last position in the tied group. The recorded order ranks 11th and its two-shot exchange ranks 23rd. These ranks depend on the chosen models and do not measure statistical significance.

## Two other ways to draw

- [The Flight of 52](flight/) builds a drawing from 49,152 calibration shots on twelve Kingston qubits. Its Python script includes an interactive mark ledger and a zero-error control. The input is a table of counts, so rearranging its rows leaves the drawing unchanged.
- [Seeded Python edition](seeded/) recreates the earlier Miró doodle generator. Choose a seed, move the sliders and export a PNG, GIF or MP4. This edition uses a pseudorandom number generator and has its own [MIT license](seeded/LICENSE).

The ordered table is common to the author's *Fourteen Turns* and *Circuit 165* analyses. The interactive pages retain the embedded drawings and records with IBM job identifiers omitted. The font licenses are included in the HTML. No script in this folder submits jobs to IBM.
