# Prediction-market coherence

[![Article DOI](https://img.shields.io/badge/IEEE%20Access-10.1109%2FACCESS.2026.3746471-00629b)](https://doi.org/10.1109/ACCESS.2026.3746471)
[![Raw data DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25334583.svg)](https://doi.org/10.5281/zenodo.25334583)
[![Project page](https://img.shields.io/badge/project%20page-silviuburz.github.io-2ea44f)](https://silviuburz.github.io/prediction-market-coherence/)
[![Code license: MIT](https://img.shields.io/badge/code-MIT-yellow)](LICENSE-code)
[![Derived data license: CC BY 4.0](https://img.shields.io/badge/derived%20data-CC%20BY%204.0-lightgrey)](LICENSE-data)
[![Python 3.12](https://img.shields.io/badge/python-3.12-3776ab?logo=python&logoColor=white)](requirements.txt)

Can the odds for a match winner, a final score and a goal total all agree?
This study checked prices across 104 World Cup matches on Polymarket.
Disagreement rose just after a goal and faded within two minutes.

Silviu Burz and Costin-Gabriel Chiru, *A Payoff-Compiled Audit of Dynamic
Coherence in Linked Prediction-Market Order Books*, IEEE Access 14 (2026),
pp. 164407–164423. See [CITATION.cff](./CITATION.cff) for the full citation.

The [four-page supplement](./docs/supplement.pdf) explains how the study
matched contracts to games and tested how settlement rules affect the results.

Use the supplied results to check the reported numbers and redraw the
figures offline. The 23.70 GB raw capture is available on request through
the Zenodo record above. The original collection and analysis scripts depend
on the authors' setup. This release does not rebuild results from raw files.

## Setup and checks

Use Python 3.12 or later in a virtual environment. Install the
[pinned requirements](./requirements.txt), then run from the repository root.
These examples use Windows PowerShell paths:

```powershell
python -m pip install -r requirements.txt
python tools\audit_provenance.py --package .
python tools\check_numeric_claims.py --package .
python code\test_grammar.py
python code\test_pipeline_fixture.py
```

The checks should find all 48 programs that produced the results and pass
354 numerical and file checks plus 67 checks of the payout rules. The final
test uses synthetic prices with a known answer: a change of +1.667 cents.
The numerical audit checks the supplied results, not the wording of the paper.

## Figures

Run the appropriate script from the [figures](./figures/) directory.
Each writes a PDF and PNG; generated images are not stored in this repository.

| Paper figure | Script |
|---|---|
| 1 | [fig1_instrument.py](./figures/fig1_instrument.py) |
| 2 | [fig2_event_time.py](./figures/fig2_event_time.py) |
| 3 | [fig3_threshold.py](./figures/fig3_threshold.py) |
| 4 | [fig5_controls.py](./figures/fig5_controls.py) |
| 5 | [fig5_non_goal_comparison.py](./figures/fig5_non_goal_comparison.py) |
| 6 | [fig4_spec_curve.py](./figures/fig4_spec_curve.py) |

## Data and records

- [code](./code/) contains the analysis scripts and tests.
  [frozen_producers](./frozen_producers/) preserves the original versions.
- [figures/data](./figures/data/) contains the results, the split between
  development and evaluation matches, and 4,573 settlement descriptions.
  It also lists 3,252 unsupported contract patterns and includes the
  validation table based on Wikipedia.
- [PROVENANCE.json](./PROVENANCE.json) records code identities, settings and
  outputs. [PROVENANCE_AUDIT.json](./PROVENANCE_AUDIT.json) accounts for the
  supplied files. SHA-256 hashes identify exact file contents.
- [CLAIM_MAP.json](./CLAIM_MAP.json) maps the numeric checks to their inputs.
  [SOURCE_FILES.sha256](./SOURCE_FILES.sha256) lists file checksums.

[RERUN_VERIFICATION.json](./RERUN_VERIFICATION.json) records a separate run
on the analysis machine. Its verdict is `differs`: after a correction to
the comparison test, two `rand_p` values for cancelled matches changed from
zero to 1/5001. Neither value appears in the paper. The commands in that
record refer to the original machine.

## Licenses

The code license covers the authors' software. The data license covers the
authors' original data and explains the separate terms for Wikipedia content
and other source text.
