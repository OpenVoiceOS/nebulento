# OVOS pipeline plugin

<!-- agent-hint
covers: the two pipeline plugins, one match, the match result, languages, context, bus messages, limits
source: pyproject.toml, nebulento/opm.py, test/test_opm.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md, hierarchical-matching.md
-->

This page says what the plugin matches, what it returns and which messages it reads. The [README](../README.md#configuration) gives the settings.

## Entry points

The package has two entry points in the `opm.pipeline` group.

| Entry point | Class | Extra setting |
|---|---|---|
| `ovos-nebulento-pipeline-plugin` | `NebulentoPipeline` | none |
| `ovos-nebulento-hierarchical-pipeline-plugin` | `HierarchicalNebulentoPipeline` | `domain_threshold` |

Each plugin has three stages in `intents.pipeline`: the id plus `-high`, `-medium` or `-low`. The id without a suffix tries the three thresholds in that order.

## A match

```python
from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus
from nebulento.opm import NebulentoPipeline

plugin = NebulentoPipeline(bus=FakeBus(), config={})
plugin.register_intent(Message("padatious:register_intent", {
    "name": "test_skill:HelloIntent",
    "samples": ["hello", "hi", "how are you", "hey there"],
    "lang": "en-US"}))
plugin.register_intent(Message("padatious:register_intent", {
    "name": "test_skill:GoodbyeIntent",
    "samples": ["goodbye", "see you later", "bye", "farewell"],
    "lang": "en-US"}))

utterance = Message("recognizer_loop:utterance")
match = plugin.match_high(["goodbye"], "en-US", utterance)
print(match.match_type, match.skill_id)  # test_skill:GoodbyeIntent test_skill
print(plugin.match_high(["set timer for five minutes"], "en-US", utterance))  # None
```

The example needs the `ovos` extra. It also needs `en-US` as `lang` or in `secondary_langs`.

A spelling error lowers the score but can stay above a threshold. With the templates `good morning`, `good evening` and `good afternoon`, the utterance `goodd morning` matches at the `-medium` stage.

## How the plugin matches an utterance

1. It ignores each utterance that has `max_words` words or more.
2. It selects the intents of the closest language.
3. For each utterance, it takes the intent with the highest score.
4. It removes that intent when the session blacklists it or its skill.
5. It removes that intent when it is disabled, or when its context gate fails.
6. It keeps the highest score of the utterances that are left.
7. It fills slots from the session context.
8. The stage returns a match when the score is above its threshold.

The plugin takes only one intent for each utterance. When step 4 or 5 removes it, the plugin does not try the second best intent for that utterance ([issue #65](https://github.com/OpenVoiceOS/nebulento/issues/65)).

## What the plugin returns

| Field | Value |
|---|---|
| `match_type` | The intent name, `<skill_id>:<intent>` |
| `match_data` | The slot values |
| `skill_id` | The part of the intent name before `:` |
| `utterance` | The utterance that matched |

`match_data` maps a slot name to the list of values that the plugin found, for example `{"song": ["rock"]}`. The plugin does not put a value from the context in a list. It returns the value as the context holds it, for example `{"song": "jazz"}`.

## Languages

- The plugin keeps one set of intents for `lang` and one for each tag in `secondary_langs`.
- A registration must carry one of these tags, after `standardize_lang`. The plugin ignores a registration for another tag.
- A `padatious:*` registration without `lang` goes to `lang`. The plugin ignores an `ovos.intent.register.template` or `ovos.entity.register` message without `lang`.
- A query uses the closest tag, at a language distance of 10 or less. With no such tag, there is no match.

## Context

A registration can carry `requires_context` and `excludes_context`. The plugin checks them against the session `intent_context`.

A declared slot that has no value from the utterance can take one from the session context. The plugin reads `<skill_id>:<slot>` first, then `<slot>`. It adds the value to the utterance and scores the intent again.

A registration can also carry `slot_blacklist`, or a `blacklist` mapping, from slot name to phrases. When a value of a slot contains one of these phrases as whole words, the plugin removes that slot from the match. The context can then fill the slot.

## Bus messages

The plugin reads these messages.

| Message | Handler | Data it reads |
|---|---|---|
| `padatious:register_intent` | `register_intent` | `name`, `samples` or `file_name`, `lang` |
| `padatious:register_entity` | `register_entity` | `name`, `samples` or `file_name`, `lang` |
| `detach_intent` | `handle_detach_intent` | `intent_name` |
| `detach_entity` | `handle_detach_entity` | `entity_name` or `name`, `lang` |
| `detach_skill` | `handle_detach_skill` | `skill_id` |
| `mycroft.skills.train` | `train` | none |
| `ovos.intent.register.template` | `handle_register_template` | `skill_id`, `intent_name`, `lang`, `samples` |
| `ovos.entity.register` | `handle_register_entity_spec` | `skill_id`, `entity_name`, `lang`, `samples` |
| `ovos.intent.deregister` | `handle_deregister_intent_spec` | `skill_id`, `intent_name` |
| `ovos.entity.deregister` | `handle_deregister_entity_spec` | `skill_id`, `entity_name`, `lang` (optional) |
| `ovos.skill.deregister` | `handle_deregister_skill_spec` | `skill_id` |
| `ovos.intent.enable` | `handle_enable_intent_spec` | `skill_id`, `intent_name` |
| `ovos.intent.disable` | `handle_disable_intent_spec` | `skill_id`, `intent_name` |

On `mycroft.skills.train`, the plugin sends `mycroft.skills.trained` at once. A registration is ready for the next query.

## What the plugin does not do

- It does not read keyword intents (`ovos.intent.register.keyword`).
- It does not read the phrases that suppress an intent, from the `.blacklist` file of an intent.
- It does not read the keywords of a `.required` file.
- A slot gets no value from free text. See [entity values](template-syntax.md#entity-values).
- The flat plugin keeps one entity for each name, for all skills. When two skills register `item`, only the first set of values stays ([issue #64](https://github.com/OpenVoiceOS/nebulento/issues/64)).

## When nothing matches

- Check that the settings section has the plugin id as its name.
- Check that the skill language is `lang` or is in `secondary_langs`.
- Check that the pipeline has a stage whose threshold is below the score.

---
[Home](index.md) · [Next →](template-syntax.md)
