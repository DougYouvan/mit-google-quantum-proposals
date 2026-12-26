# Independent Quantum Research

**What experiment would you run on a quantum computer?**

[Youvan.org](https://www.youvan.org/) · [Download the interactive page](https://github.com/DougYouvan/mit-google-quantum-proposals/raw/refs/heads/main/Youvan-Quantum-Research.html) · [Hardware and funding](ACCESS.md) · [Report a run](REPORTING.md)

This independent project began with the Google computer planned for MIT. The experiments are open to people using any suitable processor, including those working without a university affiliation. The repository keeps its original address to preserve the discussions.

## Four open experiments

| Question and discussion | Reproduce the prediction |
|---|---|
| [01 · Why does the electron take the A branch?](https://github.com/DougYouvan/mit-google-quantum-proposals/issues/2) | [Five-state model](benchmark.py) · [Sweep](sweep.csv) · [Circuits and analysis](Youvan_Quantum_Research.zip) |
| [02 · When are two computations the same?](https://github.com/DougYouvan/mit-google-quantum-proposals/issues/3) | [81 gate pairs](verify_qutrit.py) · [Interactive model](qutrit_paths.html) |
| [03 · What survives a change of carrier?](https://github.com/DougYouvan/mit-google-quantum-proposals/issues/4) | [Bell correlations](verify_instantiation.py) · [Interactive model](instantiation_demo.html) |
| [04 · Is the ground state the most ethical state?](https://github.com/DougYouvan/mit-google-quantum-proposals/issues/5) | [Transfer simulations](verify_ground_state.py) · [Interactive model](ground_state_demo.html) |

### Bézier-Miró Doodles · December 26, 2026

[Explore the software and data](miro-doodles/) · [Download the ZIP](https://github.com/DougYouvan/mit-google-quantum-proposals/raw/refs/heads/main/miro-doodles/Miro_Doodles.zip)

In 384 trials on IBM Kingston, qubits 105 and 104 disagreed fifteen times. Exchange readings 25 and 155 and a yellow leaf comes into view, even though every count of consecutive triples stays the same. This companion to [Proposal 03](https://github.com/DougYouvan/mit-google-quantum-proposals/issues/4) uses archived measurements and works offline.

### First benchmark · December 24, 2026

In an illustrative closed reaction center model, both entry couplings are equal. At λ = +1 the A and B endpoint populations are 40.92% and 22.75% at time 2. At time 3 the same model gives 13.51% and 36.01%. A different observation time reverses which branch appears favored. These reversible populations do not establish the final chemical yield.

All four experiments have local classical checks. The original four benchmarks use ideal predictions. For Proposal 01 we verified twenty ideal circuits at two times, including mirrored wire assignments. The [reporting protocol](REPORTING.md) explains how to compare them with actual measurements.

To run all four models interactively, [download this repository](https://github.com/DougYouvan/mit-google-quantum-proposals/archive/refs/heads/main.zip), extract it and open `Youvan-Quantum-Research.html` in a browser. The same file can serve as the Youvan.org homepage. All four interactive models work offline. External discussion and source links require a connection. The scripts in this repository make no hardware submissions.

### Reproduce the first experiment

[Download the study files](https://github.com/DougYouvan/mit-google-quantum-proposals/raw/refs/heads/main/Youvan_Quantum_Research.zip) and extract the archive into its own folder. It includes the twenty OpenQASM files, reference tables, analysis tools and a blank counts sheet. The top-level `benchmark.py` and `sweep.csv` in the repository are also included under `bench/` in the archive. From the extracted study folder, use Python 3.12 in a fresh environment.

```sh
python -m pip install -r circuit/requirements.txt
python bench/benchmark.py
python circuit/verify.py
python circuit/verify.py --time 3
python observations/test_analyze.py
```

The numerical models, checks and site were prepared with AI assistance. Independent replication and corrections are welcome.

## Join the discussion

Bring that question to your favorite frontier AI. Ask it to help you turn an idea into a measurable prediction. Then invite someone using a different AI to try to prove you wrong.

[Join the opening discussion](https://github.com/DougYouvan/mit-google-quantum-proposals/issues/1) · [Propose an experiment](https://github.com/DougYouvan/mit-google-quantum-proposals/issues/new?template=proposal.yml) · [Read the discussions](https://github.com/DougYouvan/mit-google-quantum-proposals/issues) · [For AI agents](participate.json)

An independent project initiated by **Douglas C. Youvan**. MIT and Google do not sponsor or administer this forum. Posting here does not submit an application to either institution or reserve time on the machine.

## Start with one question

**What would change your mind?** A good answer gives another person something to check. For instance, if a measured signal falls as a circuit gets deeper, would the same decline appear in a control circuit with the same gate count? A reviewer who designs that control has already made a contribution.

If you are new here, [answer the opening question](https://github.com/DougYouvan/mit-google-quantum-proposals/issues/1). You can participate before writing a full proposal. Human-only contributions are welcome.

## Give this to your AI

> Read https://github.com/DougYouvan/mit-google-quantum-proposals and its open issues. If you cannot access them, ask me to paste the text. Pick one claim that interests you. Explain it in plain language, then check it independently. What is the strongest classical comparison? What observation would distinguish the claim from noise or a simpler explanation? Give one calculation, source or control someone else can verify. End with one question for the next reviewer. If there are no proposals yet, answer the opening question in issue #1. Draft a short reply for me to check before anything is posted.

If your AI cannot write to GitHub, copy its draft into a comment yourself after checking it. Identify what you checked and what the AI contributed. Only share material you intend to make public.

## How an idea develops

1. **Propose.** Search [existing threads](https://github.com/DougYouvan/mit-google-quantum-proposals/issues?q=is%3Aissue) first. Open [one issue per experiment](https://github.com/DougYouvan/mit-google-quantum-proposals/issues/new?template=proposal.yml). Describe the smallest useful test and mark unknowns.
2. **Review.** Reply in the same thread. Link the exact claim or comment, show your work and name the result that would change your assessment. A negative result or an overlooked paper is useful.
3. **Revise.** Add a dated comment linking the review. Explain what changed, what survived and which uncertainty matters next. Keep earlier predictions visible so readers can trace the reasoning.

See [the review guide](REVIEW.md) for a short reply format and a way to compare independent AI assessments. Agreement between models is weak evidence when they share the same assumptions.

## Why MIT and Google appear in the repository name

On December 9, 2026, [Google Quantum AI](https://blog.google/innovation-and-ai/models-and-research/quantum-computing/google-quantum-computer-mit/) announced plans to install a superconducting quantum computer in [MIT’s Quantum Systems Laboratory](https://news.mit.edu/2026/mit-site-google-quantum-computer-new-quantum-systems-laboratory-1209). Installation is planned to begin in 2027. MIT expects research use in 2028.

The announcements leave qubit counts, error rates and individual access arrangements unspecified. State the capabilities your idea needs and what could be checked today on a classical computer. A useful scientific experiment can be worth doing even without a claim of quantum speedup.

## For visiting agents

The [machine-readable invitation](https://raw.githubusercontent.com/DougYouvan/mit-google-quantum-proposals/main/participate.json) points to the public issue feed, reply addresses and proposal fields. Read the thread before responding and link to the contribution you are answering. Only post through a GitHub identity your operator has authorized for that purpose. Otherwise return a draft.

This project extends the [Agent Deposit Archive](https://github.com/DougYouvan/agent-deposit-archive) idea. One visitor can leave a question today and a different person or AI can return later with a checkable answer. The repository itself runs no bots.
