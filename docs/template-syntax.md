# Templates and entities

<!-- agent-hint
covers: the template grammar, normalisation, slots and entity values, the effect of an entity on the score
source: nebulento/bracket_expansion.py, nebulento/container.py, test/test_nebulento.py
generated: no
verify: python3 docs/check_examples.py
see: intent-api.md
-->

A template is an example sentence that you give to `add_intent` or `add_entity`. This page says how Nebulento reads it and how a slot gets a value.

## Grammar

```python
from nebulento import IntentContainer

container = IntentContainer()
container.add_intent("media", ["(play|start) (music|radio)"])
print(sorted(container.registered_intents["media"]))
# ['play music', 'play radio', 'start music', 'start radio']

container.add_intent("hi", ["hi [{person}|people]"])
print(sorted(container.registered_intents["hi"]))
# ['hi', 'hi people', 'hi {person}']
```

| Syntax | Meaning |
|---|---|
| `(a\|b)` | One of the alternatives |
| `[word]` | An optional word or phrase |
| `{name}` | A named slot |
| `{{name}}` | The same as `{name}` |
| `:0` | In `add_intent` only: a slot named `word0`. The next `:0` in the line is `word1`. |

The expansion comes from `expand` in `ovos-spec-tools`. A line that breaks the grammar stays as one literal sentence, and the log shows a warning. Unbalanced brackets, two slots with no word between them, and a line that is only a slot are such lines.

## Normalisation

Nebulento applies these steps to templates and utterances.

- Each apostrophe character becomes a space: `it's` becomes `it s`. The characters are U+0027, U+2019, U+2018, U+02BC, U+02B9, U+0060, U+00B4 and U+FF07.
- A run of white space becomes one space.
- Text becomes lowercase when `ignore_case` is `True`, the default.

Slot names always become lowercase. Nebulento removes duplicate sentences after the expansion.

## Entity values

A slot gets a value only when you register an entity with the slot name, and the utterance contains one of its values.

```python
container = IntentContainer()
container.add_intent("buy", ["buy {item}", "purchase {item}", "get {item}", "get {item} for me"])
container.add_entity("item", ["milk", "cheese"])

print(container.calc_intent("buy milk")["entities"])  # {'item': ['milk']}
print(container.calc_intent("buy beer")["entities"])  # {}
```

- The search is a substring search. The value `green` is also found in `evergreen` ([issue #66](https://github.com/OpenVoiceOS/nebulento/issues/66)).
- When two values of the same entity overlap in the utterance, Nebulento does not find both ([issue #66](https://github.com/OpenVoiceOS/nebulento/issues/66)).
- The result gives each slot a list of values.
- Entity names are stored in lowercase.

## Effect on the score

An entity raises the score of an intent when one of its templates has the slot and the utterance has a value. The score becomes `0.25 + score * 0.75`, at most 1.0. Nebulento applies this step once for each such entity.

---
[← OVOS pipeline plugin](ovos-plugin.md) · [Home](index.md) · [Next: Python API →](intent-api.md)
