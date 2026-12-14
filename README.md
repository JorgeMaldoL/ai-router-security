# AI Router Security

CSCI 412: Network Security and Forensics

I wanted to see what would happen if the first 50 answers were correct and the client received a different answer later on. The project runs in Python. It uses sample answers, not a real AI service.

- [Report (PDF)](submission/Report.pdf) and [Word copy](submission/Report.docx)
- [Text-only presentation](submission/Slides.pptx) and [PDF copy](submission/Slides.pdf)
- [Progress report](PROGRESS.md)
- [Results](results/analysis.txt)

## What I found

Checking 15 out of 75 answers at random caught at least one problem in 342 of 500 affected sessions. That sounds better than it was. Those checks only caught 497 of the 2,500 individual changes.

I also tried using the checks I had left right after the first alert. That caught 421 changes in the first round. In the second round, when five changes were together, the same rule caught 3,298 of 7,500 changes compared with 1,461 for random checks. Neither method could give an earlier first alert than the other because both used the same checks up to that point.

## How to run it

I used Python 3.14.9. From this folder, preferably in a virtual environment:

```text
python -m pip install -r requirements.txt
python -m experiments.run_baseline
python -m experiments.audit
python -m experiments.followup
python -m experiments.analyze
python -m unittest discover -s tests -v
```

The saved CSVs are included. If you just want to check the results, run the analysis and tests. Running the experiments again replaces the CSVs. Run them in a copy if you want to keep the original timings. Do not use Python's `-O` flag because it turns off assertions used in the analysis.

## What the files do

- `src/` contains the original provider, router and client. The baseline compares the answers in `results/baseline.csv`.
- `experiments/audit.py` compares three inspection schedules, Ed25519 verification and the combined method. See `results/trials.csv` for each run and `results/summary.csv` for the totals. A blank delay means there was no correct alert. The `accepted` column counts unflagged changes, not actions taken. `us` is client loop time per response in microseconds.
- `experiments/followup.py` uses labeled positions, two session lengths, three budgets and three patterns. It writes totals to `results/followup.csv`. The separate check in `results/formatting.csv` compares the original and compact JSON.
- `experiments/analyze.py` checks the saved results and writes `results/analysis.txt`. The tests also compare the second round's scoring to the first round.

The sample checks rely on a known reference answer. The signature checks require a trusted key and run on every answer. The fixed schedule starts at a different position for each seed. The changes are also five requests apart, so it catches all five or none of them, depending on where it starts. No clean session can raise a false alarm in this setup because the router forwards it unchanged, so the zero false positives is by design and not a measured rate. A failed signature does not tell you who changed the answer. No packets were captured and no tools were executed from a response.
