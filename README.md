# Nebulento

<!-- agent-hint
covers: what nebulento is, the install line, the mycroft.conf settings, one library example, the page index
source: pyproject.toml, nebulento/opm.py, nebulento/container.py, test/test_nebulento.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

Nebulento is a fuzzy intent parser built on [rapidfuzz](https://github.com/maxbachmann/rapidfuzz). It compares an utterance with the example sentences of each intent and gives each intent a score. It has no training step. It is a Python library and an [OpenVoiceOS](https://openvoiceos.org) pipeline plugin.

## Install

The stable release on PyPI, 0.1.0, does not have `HierarchicalIntentContainer` or the hierarchical plugin. These pages describe the prereleases, so install one.

```bash
uv pip install --prerelease=allow "nebulento[ovos]"
```

Run this command in the environment that runs OpenVoiceOS, then restart OpenVoiceOS. For the library only, install `nebulento` without the `[ovos]` extra.

## Configuration

Nebulento is not in the default OpenVoiceOS pipeline. Add one or more of these stage ids to `intents.pipeline` in `mycroft.conf`.

| Stage id | The stage accepts a score above |
|---|---|
| `ovos-nebulento-pipeline-plugin-high` | `conf_high` |
| `ovos-nebulento-pipeline-plugin-medium` | `conf_med` |
| `ovos-nebulento-pipeline-plugin-low` | `conf_low` |

The `pipeline` list in your file replaces the default list, so keep the other stages in it.

`ovos-core` gives the plugin the section that has the plugin id as its name. It does not give the plugin a section named `intents.nebulento`.

```json
{
  "intents": {
    "ovos-nebulento-pipeline-plugin": {
      "strategy": "DAMERAU_LEVENSHTEIN_SIMILARITY",
      "conf_high": 0.95,
      "conf_med": 0.8,
      "conf_low": 0.5,
      "max_words": 50
    }
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `strategy` | `DAMERAU_LEVENSHTEIN_SIMILARITY` | The [match strategy](docs/strategies.md). An unknown name gives the default and a warning. |
| `conf_high` | `0.95` | The `-high` stage accepts a score above this value. |
| `conf_med` | `0.8` | The `-medium` stage accepts a score above this value. |
| `conf_low` | `0.5` | The `-low` stage accepts a score above this value. |
| `max_words` | `50` | The plugin ignores an utterance that has this number of words or more. |

In the `conf_*` keys and in `max_words`, the value `0` gives the default.

A second plugin, `ovos-nebulento-hierarchical-pipeline-plugin`, selects a skill first and then an intent of that skill. See [Hierarchical matching](docs/hierarchical-matching.md).

## Example

```python
from nebulento import IntentContainer

container = IntentContainer()
container.add_intent("hello", ["hello", "hi", "how are you", "what's up"])
container.add_intent("buy", ["buy {item}", "purchase {item}", "get {item}", "get {item} for me"])
container.add_entity("item", ["milk", "cheese"])

result = container.calc_intent("hello")
print(result["name"], result["conf"])  # hello 1.0

result = container.calc_intent("buy milk")
print(result["name"], result["entities"])  # buy {'item': ['milk']}
```

`calc_intent` has no threshold. It returns the best intent even when the score is low, so check `result["conf"]`.

## Documentation

| Page | What you get there |
|---|---|
| [OVOS pipeline plugin](docs/ovos-plugin.md) | What the plugin matches, its bus messages and its limits |
| [Templates and entities](docs/template-syntax.md) | The template grammar, slots, entity values and normalisation |
| [Python API](docs/intent-api.md) | `IntentContainer`, the result fields and intent gating |
| [Match strategies](docs/strategies.md) | The values of `MatchStrategy` |
| [Hierarchical matching](docs/hierarchical-matching.md) | Skill first, then intent |
| [Benchmark](docs/benchmark.md) | How to compare the strategies and other engines |
| [OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/nebulento/) | Where Nebulento fits in OpenVoiceOS |

## Credits

Originally an experimental research project by
[**TigreGóticoLda**](https://tigregotico.pt), polished and donated to
[OpenVoiceOS](https://openvoiceos.org). Its modernization, integration into
OpenVoiceOS, and intent benchmarking were funded by the NGI0 Commons Fund.

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

This project was funded through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund),
a fund established by [NLnet](https://nlnet.nl) with financial support from the
European Commission's [Next Generation Internet](https://ngi.eu) programme, under
the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).

## License

[Apache 2.0](LICENSE.md)
