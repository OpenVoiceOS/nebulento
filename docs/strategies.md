# Match strategies

<!-- agent-hint
covers: each MatchStrategy value and the function that it calls
source: nebulento/fuzz.py, nebulento/opm.py
generated: no
verify: python3 docs/check_examples.py
see: benchmark.md
-->

A strategy is the function that scores an utterance against one sentence. Each score is from 0.0 to 1.0. An intent takes the highest score of its sentences. One container uses one strategy for all its intents.

| `MatchStrategy` value | Function |
|---|---|
| `SIMPLE_RATIO` | `difflib.SequenceMatcher` ratio |
| `RATIO` | `rapidfuzz.fuzz.ratio` |
| `PARTIAL_RATIO` | `rapidfuzz.fuzz.partial_ratio` |
| `TOKEN_SORT_RATIO` | `rapidfuzz.fuzz.token_sort_ratio` |
| `TOKEN_SET_RATIO` | `rapidfuzz.fuzz.token_set_ratio` |
| `PARTIAL_TOKEN_RATIO` | `rapidfuzz.fuzz.partial_token_ratio` |
| `PARTIAL_TOKEN_SORT_RATIO` | `rapidfuzz.fuzz.partial_token_sort_ratio` |
| `PARTIAL_TOKEN_SET_RATIO` | `rapidfuzz.fuzz.partial_token_set_ratio` |
| `DAMERAU_LEVENSHTEIN_SIMILARITY` | `rapidfuzz.distance.DamerauLevenshtein.normalized_similarity` |

`DAMERAU_LEVENSHTEIN_SIMILARITY` is the default. It compares characters, so a small spelling error costs little.

## How to select one

- Keep the default when a wrong intent is worse than no intent.
- Try `TOKEN_SORT_RATIO` when users change the order of words.
- Try `TOKEN_SET_RATIO` when users add or leave out words, and check the matches that are wrong.
- Do not use a `PARTIAL_*` strategy to decide whether an intent fires. It scores a part of a sentence, so unrelated utterances can score high.

The thresholds `conf_high`, `conf_med` and `conf_low` apply to the scores of the selected strategy. Measure your own intents after a change. The [benchmark](benchmark.md) runs each strategy.

## How to set it

In Python, give the value to the constructor. You can also get it from its name.

```python
from nebulento import IntentContainer, MatchStrategy

container = IntentContainer(fuzzy_strategy=MatchStrategy["TOKEN_SET_RATIO"])
```

In the pipeline plugin, give the name in the `strategy` setting. The [README](../README.md#configuration) shows the settings section.

---
[← Python API](intent-api.md) · [Home](index.md) · [Next: Hierarchical matching →](hierarchical-matching.md)
