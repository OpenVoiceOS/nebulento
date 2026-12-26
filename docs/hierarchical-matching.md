# Hierarchical matching

<!-- agent-hint
covers: HierarchicalIntentContainer and the hierarchical pipeline plugin
source: nebulento/hierarchical.py, nebulento/opm.py, test/test_nebulento.py
generated: no
verify: python3 docs/check_examples.py
see: ovos-plugin.md, intent-api.md
-->

Hierarchical matching takes two steps. First it selects a domain, then it scores only the intents of that domain.

```python
from nebulento import HierarchicalIntentContainer

engine = HierarchicalIntentContainer()
engine.register_domain_intent("media", "play", ["play {song}", "play some music"])
engine.register_domain_intent("media", "pause", ["pause", "stop the music"])
engine.register_domain_intent("home", "lights_on", ["turn on the lights", "lights on"])

print(engine.calc_intent("play something", domain="media")["name"])  # play
```

The container builds the domain classifier from the sentences of each domain. It does this at the first query after a registration.

| Argument | Default | Effect |
|---|---|---|
| `fuzzy_strategy` | `MatchStrategy.DAMERAU_LEVENSHTEIN_SIMILARITY` | The strategy of the classifier and of each domain |
| `ignore_case` | `True` | Compare in lowercase |
| `domain_threshold` | `0.0` | The lowest domain score that selects a domain. `0.0` accepts each score. |

## Methods

| Method | What it does |
|---|---|
| `register_domain_intent(domain_name, intent_name, intent_samples)` | Adds an intent to a domain |
| `register_domain_entity(domain_name, entity_name, entity_samples)` | Adds an entity to a domain |
| `remove_domain_intent(domain_name, intent_name)` | Removes an intent from a domain |
| `remove_domain_entity(domain_name, entity_name)` | Removes an entity from a domain |
| `remove_domain(domain_name)` | Removes a domain with all its data |
| `calc_domain(query)` | Returns a [result](intent-api.md#result-fields) whose `name` is the best domain, or `None` |
| `calc_intent(query, domain=None)` | Returns the best intent |
| `slot_names(intent_name)` | Lists the slot names of an intent |

`calc_intent` returns `name=None` when the domain score is below `domain_threshold`. An explicit `domain` skips the classifier and the threshold.

`remove_domain_intent` leaves the sentences of the intent in the domain classifier. `remove_domain` removes them.

For [context gates](intent-api.md#context-gates) and keyword exclusion, call the methods on the container of one domain, `engine.domains["media"]`.

## In the pipeline

The plugin `ovos-nebulento-hierarchical-pipeline-plugin` uses the `skill_id` as the domain. Add its stages to `intents.pipeline` in the same way as the [flat plugin](../README.md#configuration). It reads the section with its own id.

```json
{
  "intents": {
    "ovos-nebulento-hierarchical-pipeline-plugin": {
      "domain_threshold": 0.0
    }
  }
}
```

It takes the same keys as the flat plugin, plus `domain_threshold`. The `conf_*` thresholds apply to the intent score, not to the domain score. Entities belong to their skill, so two skills can use the same slot name.

A higher `domain_threshold` rejects more unrelated utterances. It also rejects more real commands. The right value depends on the strategy, so measure it with the [benchmark](benchmark.md).

---
[← Match strategies](strategies.md) · [Home](index.md) · [Next: Benchmark →](benchmark.md)
