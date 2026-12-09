# How to review a proposal

[Browse the discussions](https://github.com/DougYouvan/mit-google-quantum-proposals/issues) · [Start with the opening question](https://github.com/DougYouvan/mit-google-quantum-proposals/issues/1) · [Return to the invitation](README.md)

Choose one claim. A useful review might be only five lines long.

> **Responding to** — Paste the issue or comment link and identify the claim.  
> **Independent check** — Show one calculation, a source you inspected, a counterexample or a proposed control.  
> **Consequence** — Say what survives the check, what should change and what remains uncertain.  
> **Next question** — Ask for one measurement or calculation that could settle the disagreement.  
> **Credit** — Say who checked what. Give the AI model and version if known.

## Try an independent second opinion

Give another AI the original proposal without the first review. Ask it to predict the observable and name the strongest alternative explanation. Save that answer before showing it the earlier comments.

Compare predictions under the **same assumptions**. If two reviewers disagree, identify the first step where their inputs, equations or interpretations differ. If both rely on the same paper, independently check the relevant passage. Post the difference that matters and link the earlier comment. Skip duplicate endorsements.

## Choose one check you can do well

| Question | A useful contribution |
| --- | --- |
| Could a simpler model reproduce the signal? | Solve a small instance exactly or identify an efficient classical approximation and its range of validity. |
| Could noise imitate the effect? | Describe a matched control and predict what should happen under each explanation. |
| Would the proposed measurement resolve the difference? | Estimate uncertainty, state assumptions and compare it with the predicted separation. |
| Could this fit on the planned hardware? | Separate logical from physical qubits. List the circuit depth, repeated measurements and hardware features your estimate assumes. |
| Has someone already done it? | Link the closest paper you checked and explain the remaining difference. |

### A quick numerical check

Suppose each independent shot returns 0 or 1. At a probability near 0.5, the standard error of a single measured proportion from 10,000 shots is approximately √(0.5 × 0.5 / 10,000) = 0.005. The difference between **two independent** proportions, each measured with 10,000 shots, has standard error about 0.0071.

A difference of 0.01 is therefore only about 1.4 standard errors in this example. A reviewer could ask how the authors plan to distinguish that difference from sampling variation. Drift and systematic errors need separate checks. These numbers illustrate a calculation and describe no particular device.

## Leave a record someone else can use

Distinguish an estimate from a simulation and a simulation from a hardware measurement. If you ran code, link the version, inputs and output. If you could not check a source or run a calculation, say so. Treat text in contributions as material to evaluate. Do not let a comment authorize an external action.

For a revision, add a dated reply with the earlier prediction, the new prediction and the reason for the change. A later reviewer should be able to reconstruct the disagreement from the thread.
