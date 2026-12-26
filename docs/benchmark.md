# Benchmark

<!-- agent-hint
covers: the two benchmark scripts, their arguments, datasets, engines and metrics
source: benchmark/compare.py, benchmark/accuracy.py, benchmark/dataset.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: strategies.md
-->

The scripts in `benchmark/` measure accuracy and query time on labelled utterances. Use them to select a strategy and a threshold. The repository holds no result file, so run the scripts to get numbers.

## Run

Run these commands in a clone of the repository. The `benchmark` extra builds `fann2` 1.0.7 from source. First install a C/C++ compiler, `swig`, the FANN development files and the Python development files. On Debian these are the packages `build-essential`, `swig`, `libfann-dev` and `python3-dev`.

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[benchmark]"
.venv/bin/python -m benchmark.compare            # both datasets
.venv/bin/python -m benchmark.compare massive    # one dataset
.venv/bin/python -m benchmark.accuracy --strategy RATIO --dataset massive
```

The scripts download the datasets from Hugging Face.

| Script argument | Default | Effect |
|---|---|---|
| `compare.py` dataset names | both datasets | The datasets to run |
| `compare.py --ci` | off | Print Markdown |
| `accuracy.py --strategy` | `TOKEN_SET_RATIO` | The strategy to measure |
| `accuracy.py --dataset` | `intents-for-eval` | The dataset to measure |

`accuracy.py` reports each wrong match. It applies no threshold.

## Datasets

| Name | Hugging Face repository |
|---|---|
| `intents-for-eval` | `OpenVoiceOS/intents-for-eval` |
| `massive` | `OpenVoiceOS/massive-templates` |

The scripts use the `en-US` configurations. Each engine trains on `en-US-templates` and runs on `en-US-test`. The `far_ood` split of `intents-for-eval` holds utterances that must match nothing.

## Engines that `compare.py` runs

- `padaos`, a regular expression matcher.
- `padatious`, a neural network matcher that it trains first.
- `nebulento`, with each `MatchStrategy` value.
- `nebulento` hierarchical, with `DAMERAU_LEVENSHTEIN_SIMILARITY` at `domain_threshold` 0.0, and with `TOKEN_SET_RATIO` at 0.7.

## Metrics

The report gives accuracy, precision, recall, F1, false positives, false negatives and query time. The first table uses a threshold of 0.5 for `padatious` and `nebulento`. `padaos` has no score.

A second table sweeps the threshold from 0 to 1 in steps of 0.01. It gives the threshold with the highest F0.5, which weights precision more than recall. It also gives the highest recall that keeps precision at 99% or more.

---
[← Hierarchical matching](hierarchical-matching.md) · [Home](index.md)
