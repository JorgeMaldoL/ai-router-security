# CSCI 412 progress report

Jorge L. Maldonado | December 14, 2026

## What changed

The original comparison used five spaced changes. I repeated the comparison with one change and with five changes in a row. With 15 checks per 75 responses, the adaptive method found fewer spaced changes than random sampling (1,255 vs. 1,475), but more consecutive changes (3,298 vs. 1,461). Each comparison used 7,500 changed responses per method. The first alert stayed the same because both methods started with the same checks.

## Where to find the work

The final report has 27 pages, 10 figures, two tables and 13 annotated references. Slides.pptx has 14 editable text-only slides. Report.pdf and Slides.pdf preserve the layout. The program, CSV files and tests are in the project folder.

## Course requirements by week

This is a checklist against the course plan, not a record of past weekly submissions.

1. Topic and research question: report pages 3-4. Annotated sources: pages 26-27.
2. Opening material: abstract, introduction and scope on pages 2-4.
3. Thematic literature review and research gap: pages 5-7.
4. Design, tools, controls and metrics: pages 8-11.
5. Environment: Python 3.14.9 with cryptography 51.0.1. See requirements.txt.
6. Baseline: 75 sample responses with five changes. See results/baseline.csv.
7. Initial and expanded experiments: 5,000 method records and 81,000 follow-up schedule evaluations. Final cutoff: December 14, 2026, Eastern time.
8. Analysis: pages 12-21, results/analysis.txt and experiments/analyze.py.
9. Comparison with Liu et al. and NIST monitoring guidance: page 23.
10. Discussion, recommendations and limitations: pages 22-25.
11. Report and presentation prepared. Course submission and presentation are separate.

## Verification

All 12 tests passed in a clean project copy. All five CSVs reproduced the original non-timing values. The follow-up used labeled records, not live API traffic. Checking a session is different from verifying every answer.
