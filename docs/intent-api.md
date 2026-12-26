# Python API

<!-- agent-hint
covers: IntentContainer arguments and methods, result fields, order of equal scores, context and keyword gates
source: nebulento/__init__.py, nebulento/container.py, test/test_nebulento.py
generated: no
verify: python3 docs/check_examples.py
see: template-syntax.md, hierarchical-matching.md
-->

Use `IntentContainer` to match intents in your own code, without OpenVoiceOS. The [README](../README.md#example) has the first example. `HierarchicalIntentContainer` has its [own page](hierarchical-matching.md).

```python
from nebulento import IntentContainer, MatchStrategy

container = IntentContainer(fuzzy_strategy=MatchStrategy.TOKEN_SET_RATIO)
```

| Argument | Default | Effect |
|---|---|---|
| `fuzzy_strategy` | `MatchStrategy.DAMERAU_LEVENSHTEIN_SIMILARITY` | The [similarity function](strategies.md) |
| `ignore_case` | `True` | Compare in lowercase |

## Methods

| Method | What it does |
|---|---|
| `add_intent(name, lines)` | Adds an intent from [templates](template-syntax.md) |
| `remove_intent(name)` | Removes an intent |
| `add_entity(name, lines)` | Adds the values of a slot |
| `remove_entity(name)` | Removes an entity |
| `calc_intent(query)` | Returns the best result |
| `calc_intents(query)` | Gives one result for each intent that passes the gates, in registration order |
| `slot_names(intent_name)` | Lists the slot names of an intent |

The property `intent_names` lists the intents. `add_intent` and `add_entity` raise `RuntimeError` for a name that exists. Remove the name first. To remove a name that does not exist is not an error.

## Result fields

| Field | Value |
|---|---|
| `name` | The intent name, or `None` |
| `conf` | The score, from 0.0 to 1.0 |
| `entities` | Slot name to list of values |
| `best_match` | The expanded template with the highest score |
| `utterance` | The normalised utterance |
| `utterance_consumed` | The words of the utterance that are in `best_match`, and the entity values |
| `utterance_remainder` | The other words |
| `match_strategy` | The name of the strategy |

An entity value of more than one word can be in the consumed field and in the remainder field.

`name` is `None` when no intent is left to score: no intent is registered, each one has no sentences, or the gates remove each one. In all other cases, `calc_intent` returns an intent, also when the score is low. Set your own threshold on `conf`.

When two intents have the same score, the intent with more consumed words wins. Then the name that sorts first wins.

## Context gates

A gate applies to one intent name. `set_context` makes a context active for that intent only.

```python
from nebulento import IntentContainer

container = IntentContainer()
container.add_intent("purchase", ["buy {item}", "order {item}"])
container.add_intent("hello", ["hello", "hi"])
container.require_context("purchase", "authenticated")

print(container.calc_intent("buy milk")["name"] == "purchase")  # False
container.set_context("purchase", "authenticated")
print(container.calc_intent("buy milk")["name"])  # purchase
```

| Method | What it does |
|---|---|
| `require_context(intent_name, context_name)` | The intent needs this context. More calls add more requirements. |
| `unrequire_context(intent_name, context_name)` | Removes the requirement |
| `exclude_context(intent_name, context_name)` | The context stops the intent |
| `unexclude_context(intent_name, context_name)` | Removes the exclusion |
| `set_context(intent_name, context_name, context_val=None)` | Makes the context active |
| `unset_context(intent_name, context_name)` | Makes the context inactive |

## Keyword exclusion

`exclude_keywords(intent_name, samples)` removes an intent from a query that contains one of the keywords. The check ignores case. A keyword of one word must be a whole word of the query.

```python
container = IntentContainer()
container.add_intent("music", ["play music", "start music"])
container.add_intent("stop", ["stop", "cancel"])
container.exclude_keywords("music", ["stop"])

print(container.calc_intent("stop the music")["name"] == "music")  # False
print(container.calc_intent("play music")["name"])  # music
```

---
[← Templates and entities](template-syntax.md) · [Home](index.md) · [Next: Match strategies →](strategies.md)
