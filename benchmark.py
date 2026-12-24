"""Exact closed-system reference for Youvan.org Proposal 01.

Run with Python 3 and NumPy. This script checks the model and writes sweep.csv
and summary.csv beside itself. It does not submit jobs to quantum hardware.
"""

import csv
from pathlib import Path

import numpy as np


BASIS = ("000", "001", "010", "101", "110")
SWAP = [0, 2, 1, 4, 3]
LAMBDAS = (-1.0, -0.5, 0.0, 0.5, 1.0)
TIMES = np.arange(101) / 20.0
COLUMNS = ("lambda", "time", "P", "B_A", "B_B", "H_A", "H_B", "total", "D")
MIN_TOTAL = 1e-10


def hamiltonian(lam):
    """Illustrative H in order P*, B_A, B_B, H_A, H_B, in common energy units."""
    ga, gb = 0.8 + 0.25 * lam, 0.8 - 0.25 * lam
    return np.array([
        [0.0, 0.7, 0.7,  0.0,   0.0],
        [0.7, 0.5, 0.0,   ga,   0.0],
        [0.7, 0.0, 0.5,  0.0,    gb],
        [0.0,  ga, 0.0, -0.25,  0.0],
        [0.0, 0.0,  gb,  0.0, -0.25],
    ])


def populations(lam, time):
    """Apply exp(-iHt) to P*. Accept one time or an array of times."""
    energies, vectors = np.linalg.eigh(hamiltonian(lam))
    phases = np.exp(-1j * np.asarray(time)[..., None] * energies)
    state = (phases * vectors[0].conj()) @ vectors.T
    return np.abs(state) ** 2


def observables(p):
    """Total H occupancy and signed contrast, undefined near zero occupancy."""
    a, b = p[..., 3], p[..., 4]
    total = a + b
    contrast = np.divide(a - b, total, out=np.full_like(total, np.nan),
                         where=total >= MIN_TOTAL)
    return total, contrast


def verify(data):
    """Check all time points before writing either file."""
    for lam, p in data.items():
        h = hamiltonian(lam)
        np.testing.assert_allclose(h, h.conj().T, atol=1e-14, rtol=0)
        np.testing.assert_allclose(h[np.ix_(SWAP, SWAP)], hamiltonian(-lam),
                                   atol=1e-14, rtol=0)
        np.testing.assert_allclose(p[0], [1, 0, 0, 0, 0], atol=1e-13, rtol=0)
        np.testing.assert_allclose(p.sum(axis=1), 1, atol=1e-13, rtol=0)
        np.testing.assert_allclose(p[:, SWAP], data[-lam], atol=1e-13, rtol=0)
        total, d = observables(p)
        other_total, other_d = observables(data[-lam])
        np.testing.assert_allclose(total, other_total, atol=1e-13, rtol=0)
        np.testing.assert_allclose(d, -other_d, atol=1e-10, rtol=0, equal_nan=True)
        if not np.isnan(d[0]) or not np.all(np.isfinite(d[1:])):
            raise ValueError("Contrast should be undefined only at time zero.")


def number(x):
    """Use a blank for undefined contrast and suppress numerical negative zero."""
    if np.isnan(x):
        return ""
    return f"{0.0 if abs(x) < 5e-13 else x:.12f}"


def main():
    data = {lam: populations(lam, TIMES) for lam in LAMBDAS}
    verify(data)
    rows = []
    for lam, p in data.items():
        total, d = observables(p)
        for t, prob, combined, contrast in zip(TIMES, p, total, d):
            values = [number(x) for x in (*prob, combined, contrast)]
            rows.append([f"{lam:g}", f"{t:.2f}", *values])

    directory = Path(__file__).resolve().parent
    summary = [row for row in rows if row[1] == "2.00"]
    for name, records in (("sweep.csv", rows), ("summary.csv", summary)):
        with (directory / name).open("w", encoding="utf-8", newline="") as output:
            writer = csv.writer(output, lineterminator="\n")
            writer.writerow(COLUMNS)
            writer.writerows(records)
    print(f"Checks passed. Wrote {len(rows)} sweep rows and {len(summary)} summary rows.")


if __name__ == "__main__":
    main()
