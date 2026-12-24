# Nebulento documentation

<!-- agent-hint
covers: the reading order of the docs pages
source: nebulento/, benchmark/
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

Nebulento finds the intent whose example sentences are closest to what the user said. The [README](../README.md#install) gives the install steps.

| Page | What you get there |
|---|---|
| [OVOS pipeline plugin](ovos-plugin.md) | What the plugin matches, what it returns, its bus messages and its limits |
| [Templates and entities](template-syntax.md) | How to write example sentences, and how a slot gets a value |
| [Python API](intent-api.md) | How to use `IntentContainer` in your code, and how to gate an intent |
| [Match strategies](strategies.md) | The similarity function behind each `MatchStrategy` value |
| [Hierarchical matching](hierarchical-matching.md) | How to select a domain first, then an intent |
| [Benchmark](benchmark.md) | The commands that measure the strategies and two other engines |
