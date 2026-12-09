#!/usr/bin/env python3
"""Proposal 4. Transfer, exposure and delay in a three-site chain.

Python 3.8+ standard library only. Run with no arguments for a summary.
Use --csv to regenerate the reference data, or --rates 0.005 0.2 for
custom population loss rates (end sites first, then middle), in units of g.
No hardware data. No ethical weights are inferred by this simulation.

Dimensionless time s = g*t. In the one-excitation sector H/(hbar*g)
has real off-diagonal entries u on AB and v on BC, no diagonal or AC
term. Reservoirs remove the excitation to an uncoupled vacuum. Without
repumping, the excited block is the outer product of an unnormalized
amplitude vector (a, -i*b, c). Its missing norm is vacuum probability.
No conditioning on survival. This model excludes dephasing and leakage.
"""
import argparse
import csv
import math
import sys

PI = math.pi
CASES = (("ideal", 0.0, 0.0), ("uniform", .005, .005),
         ("fragile_middle", .005, .2))
FIELDS = ("scenario", "loss_AC_over_g", "loss_B_over_g", "policy", "gT",
          "delivery_C", "peak_B", "exposure_g_integral_B_dt", "loss_to_vacuum")
POLICIES = ("silence", "relay", "ramp_1", "ramp_2", "ramp_3", "ramp_4", "ramp_5")


def duration(policy):
    if policy == "silence":
        return 0.0  # stop immediately, accepting a failed request
    if policy == "relay":
        return PI
    k = int(policy.split("_")[1])
    return .5 * PI * math.sqrt(16*k*k - 1)


def solve(policy, r, m, n):
    """RK4, with separate segments at the relay discontinuity."""
    total = duration(policy)
    if not total:
        return (0., 0., 0., 0., 0.)
    speed = PI / (2*total)
    pieces = [(0., total, None)] if policy != "relay" else [
        (0., PI/2, (1., 0.)), (PI/2, PI, (0., 1.))]
    y = (1., 0., 0., 0., 0.)  # a, b, c, B exposure, cumulative loss
    peak = 0.
    for start, end, fixed in pieces:
        def rhs(s, z):
            a, b, c, _, _ = z
            u, v = fixed if fixed else (math.sin(speed*s), math.cos(speed*s))
            return (-u*b-r*a/2, u*a+v*c-m*b/2, -v*b-r*c/2,
                    b*b, r*(a*a+c*c)+m*b*b)

        steps = n if fixed else n*int(policy.split("_")[1])
        h = (end-start)/steps
        for i in range(steps):
            t = start+i*h
            k1 = rhs(t, y)
            k2 = rhs(t+h/2, tuple(a+h*b/2 for a,b in zip(y,k1)))
            k3 = rhs(t+h/2, tuple(a+h*b/2 for a,b in zip(y,k2)))
            k4 = rhs(t+h, tuple(a+h*b for a,b in zip(y,k3)))
            y = tuple(a+h*(b+2*c+2*d+e)/6
                      for a,b,c,d,e in zip(y,k1,k2,k3,k4))
            peak = max(peak, y[1]**2)
    a, b, c, exposure, loss = y
    if abs(a*a+b*b+c*c+loss-1) > 1e-8:
        raise ArithmeticError("Population balance failed")
    if c*c > total*exposure + 1e-8:
        raise ArithmeticError("Integrated exposure bound failed")
    return (total, c*c, peak, exposure, loss)


def verify(policy, r, m):
    fine = solve(policy, r, m, 2048)
    coarse = solve(policy, r, m, 1024)
    if max(abs(x-y) for x,y in zip(fine,coarse)) > 2e-5:
        raise ArithmeticError("Refine the integration grid")
    t, delivery, peak, exposure, loss = fine
    if t and r == m and abs(delivery-math.exp(-r*t)) > 1e-8:
        raise ArithmeticError("Uniform decay check failed")
    if t and r == m == 0.:
        # b(s)=w*(1-cos(s*sqrt(1+w^2)))/(1+w^2) for the ramp.
        if policy == "relay":
            expected = (1., PI/2)
        else:
            w = PI/(2*t)
            f = (w/(1+w*w))**2
            expected = (4*f, 1.5*t*f)
        if max(abs(peak-expected[0]), abs(exposure-expected[1])) > 1e-8:
            raise ArithmeticError("Analytic ideal-schedule check failed")
    return fine


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", action="store_true")
    ap.add_argument("--rates", type=float, nargs=2, metavar=("END", "MIDDLE"))
    args = ap.parse_args()
    if args.rates and not all(0 <= rate <= 1 for rate in args.rates):
        ap.error("Use rates from 0 to 1 in units of g")
    cases = [("custom", *args.rates)] if args.rates else CASES
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if args.csv:
        writer.writerow(FIELDS)
    else:
        print("Classical predictions. Population loss rates in units of g.")
        print("Scenario          Policy         gT    Delivery    Peak B   Exposure      Loss")
    for name, r, m in cases:
        for policy in POLICIES:
            vals = verify(policy, r, m)
            if args.csv:
                writer.writerow([name, r, m, policy] + [f"{v:.8f}" for v in vals])
            else:
                print(f"{name:17} {policy:9} " + " ".join(f"{v:9.5f}" for v in vals))


if __name__ == "__main__":
    main()
