# Research notebooks

This repository preserves three Kaggle notebooks with saved code and, where available, cell outputs.

| Notebook | Scope |
| --- | --- |
| notebook1.ipynb | Environment checks, synthetic demo dataset and initial exploratory analysis |
| notebook2.ipynb | Gymnasium CartPole/PPO baseline experiments and saved-model evaluation |
| notebook-3-real-dataset-eda.ipynb | Hydraulic sensor dataset exploration and feature preparation |

These are separate exploratory stages, not evidence of a deployed UAV system. CartPole and hydraulic equipment are proxy experiments, not flight validation.

## Verify what was saved

Run `python3 notebook_audit.py` in the repository root. It reports code-cell counts, saved output counts, saved error types and Kaggle-specific path usage without executing notebooks or downloading datasets. `python3 -m unittest discover -s tests -v` runs the offline regression tests.

Saved execution counts and outputs are historical metadata, not proof that a new run succeeds. Use Kaggle to attach the original datasets and execute cells in order. Outputs written to /kaggle/working (CSV/JSON files, plots, model weights) must be exported separately if not tracked here. The source notebooks and historical outputs remain unchanged.

The audit also prints a SHA-256 fingerprint of each notebook and identifies saved outputs without execution counts. Compare hashes to establish exactly which notebook version was shared. Missing counts are reported as metadata warnings, not proof of fabricated or invalid results.

The `code_sha256` field fingerprints the ordered code-cell sources independently of saved outputs, execution counts and markdown. It complements the exact-file SHA-256; it is not a reproducibility guarantee for external dependencies or datasets.
