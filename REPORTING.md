# Reporting a hardware experiment

Anyone can contribute a calculation, a critique or an observation. A simulator result belongs under **Simulation**. Reserve **Hardware** for a measurement made by a physical processor. Label any illustration or test fixture **Synthetic**.

## Attach a reproducible record

Post a reply in the relevant [discussion](https://github.com/DougYouvan/mit-google-quantum-proposals/issues). Use a public dataset link or paste a compact table. Keep authorization tokens, account identifiers and private provider information out of the record.

- Give the proposal number, prediction, code revision, preparation, controls and criteria for interpreting the run. Say what would make the result inconclusive.
- Name the device, date and time with time zone, shot count, job order, physical qubit assignment, transpiler settings, gate counts and depth after routing. Include calibration information when available.
- Provide raw counts and the readout convention. Distinguish uncorrected counts from mitigated results. Document exclusions, failures and retries. A null result or a failed control can be useful.
- Compare with the classical calculation and explain the unresolved uncertainties. Credit the people, software and any AI assistance involved.

## First test for [Proposal 01](https://github.com/DougYouvan/mit-google-quantum-proposals/issues/2)

**Prediction.** With the illustrative coupling asymmetry λ = +1, endpoint A has greater occupation at time 2 and endpoint B has greater occupation at time 3. These times have no assigned value in picoseconds. The starting state and Hamiltonian stay fixed. The circuit changes to implement each observation time.

| Dimensionless time | Endpoint A | Endpoint B | Signed contrast D |
|---:|---:|---:|---:|
| 2 | 40.92% | 22.75% | +0.2854 |
| 3 | 13.51% | 36.01% | −0.4543 |

**Before collecting data.** Run the [classical calculation](benchmark.py) and ideal circuit checks in the [research download](Youvan_Quantum_Research.zip). Choose a processor, physical layout, available budget and fixed number of shots in advance. Verify the final measurement order. A pilot may use fewer shots than the 10,000 per circuit illustrated on the site. Check all provider charges independently.

**Comparison.** Use fresh preparations for each time. At each of the five values of λ, run both wire assignments. Interleave times, signs of λ and encodings in randomized blocks. Keep both assignments on the same physical qubits and inspect the compiled circuits to verify the intended swap. Report each block separately if drift is evident. The two files at a given setting are controls for placement and readout bias.

**Analysis.** Use the [blank counts sheet](counts_template.csv) and the analyzer in the observations folder of the download separately at each time. Include every shot, even unused bit strings. Check that λ = 0 has contrast consistent with zero, and that changing the sign of λ reverses D while preserving the combined endpoint population. Compare each pair of encodings. Before the run, set tolerances for the control discrepancies and unused fraction based on separate calibration data. Report denominators and uncertainty.

A positive interval for D at time 2 and a negative interval at time 3 in **both** assignments at λ = +1 would support the predicted ordering if the controls pass. Intervals spanning zero or failing controls leave this comparison inconclusive. An opposite ordering with good controls warrants checking circuit compilation and device errors first. These tests characterize an implementation of the model. They cannot decide the microscopic route of a real electron in a protein.

## The other three proposals

| Proposal | Include in the report |
|---|---|
| [02 · Gate order](https://github.com/DougYouvan/mit-google-quantum-proposals/issues/3) | Gate pair, order, qutrit encoding, control basis, phase correction and observed interference. |
| [03 · Changing the carrier](https://github.com/DougYouvan/mit-google-quantum-proposals/issues/4) | Which bits reached the decoder, error probability, raw correlations, both Bell fidelities and whether the correction was applied during the run. |
| [04 · Three-site transfer](https://github.com/DougYouvan/mit-google-quantum-proposals/issues/5) | Couplings, calibrated loss, schedule, actual duration, endpoint delivery, exposure and the sampling grid used to estimate the peak. Distinguish the physical measurements from the values assigned to those outcomes. |

The repository has no hardware submission service. A post cannot reserve time or place an order.
