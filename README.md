# Attribute Gate

A review bench and native QuAC extension study based on Wu and Lemieux’s [QuAC paper](https://www.carolemieux.com/quac_oopsla_2024.pdf).

**Result:** on 192 prospectively selected annotation slots from six CPython 3.12.12 standard-library modules, requiring every observed attribute reduced suggestions without new mypy diagnostics from 123 to 95. The coverage-first control also reached 123. The strict gate had one gain and 29 losses. Its single gain uses `Any`, so the quieter checker does not establish a precise type.

[Open the review bench](https://harsh23kashyap.github.io/attribute-gate/). Compare saved policy outcomes, inspect the actual function and root-matching class queries, and export a personal review with its evidence. The browser replays recorded results; it runs neither QuAC nor mypy and does not apply a code patch.

## Evidence

- `PROTOCOL.md` and `EXECUTION_FREEZE.json`: prospective definitions and execution hashes.
- `inputs/`: 446 eligible slots, 192 hash-selected slots, pinned raw and annotation-stripped modules.
- `results/first/` and `results/fresh/`: all three arms, raw checker output and independent checks.
- `RESULTS.md`: results, examples and limitations.
- `REPRODUCTION.json`: first/fresh comparison. Predictions, checker evaluations and summaries match; native enumeration and score roundoff differ. 59/90 registered JSON files are byte-identical, not all 90.
- `SCIENTIFIC_SEAL.json`: protected evidence bytes.
- `PAPER_READ_COVERAGE.json` and `READING_NOTES.md`: source reading coverage and relation to prior work.

This is a bounded extension study, not a reproduction of QuAC’s published benchmark tables. Checker acceptance is not runtime soundness or ground-truth typing. Many fixtures already have checker errors; the primary measure counts no *new* diagnostics, not error-free programs. The paper already discusses ranking weaknesses and checker integration. No novel type-system claim is made.

## Inspect the saved release

Python 3.12 and Node are sufficient for the static checks:

```sh
python3 verify_release.py
node --check website/app.js
python3 -m http.server 4591 --directory website
```

Open `http://127.0.0.1:4591/`. The site has no remote dependencies or analytics. Personal notes remain in this browser unless exported.

## Re-execute the research

Use a separate output directory; preserve both registered runs. Native QuAC imports target modules dynamically. Only the included pinned standard-library snapshots were used here; do not run unknown target projects without examining them.

```sh
git clone https://github.com/jifengwu2k/quac.git author-code
git -C author-code checkout 148886944fb193ed0d061a58b2db8c812479319a
python3.12 -m venv .venv
.venv/bin/pip install -r sources/environment-lock.txt
.venv/bin/python analysis/preflight.py
.venv/bin/python analysis/run_study.py --help
```

The author example compatibility preflight reproduced its documented predictions with 32 error-level and four warning-level log lines. Current dependency versions differ from the paper environment. The separate 1.7 GB Zenodo artifact was not downloaded. Relevant source modules were read, not every author-repository file.

See `NOTICE.md` for attribution and `UI_REVIEW.md` for observed checks and remaining manual work. This independent study has no affiliation with the paper’s authors or UBC.
