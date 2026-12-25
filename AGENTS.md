# AGENTS.md

Nebulento is a fuzzy intent parser built on rapidfuzz. It is a Python library and two `opm.pipeline` plugins.

## Map

| Path | Contents |
|---|---|
| `nebulento/__init__.py` | Public names: `IntentContainer`, `HierarchicalIntentContainer`, `MatchStrategy` |
| `nebulento/container.py` | Registration, scoring, entities, context and keyword gates |
| `nebulento/hierarchical.py` | Domain classifier and one `IntentContainer` for each domain |
| `nebulento/fuzz.py` | `MatchStrategy` and the similarity functions |
| `nebulento/bracket_expansion.py` | Normalisation of templates and utterances, deprecated expansion functions |
| `nebulento/opm.py` | `NebulentoPipeline`, `HierarchicalNebulentoPipeline`, bus handlers |
| `nebulento/version.py` | Version block, written by the release workflows |
| `test/` | Unit tests, plugin tests, `ovoscope` tests |
| `benchmark/` | Comparison of the strategies with `padaos` and `padatious` |
| `docs/` | User pages and `check_examples.py` |

## Setup and tests

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test/                                          # build-tests.yml, coverage.yml
.venv/bin/pytest test/test_ovoscope_e2e.py test/end2end/        # ovoscope.yml
ruff check .                                                    # lint.yml
python3 docs/check_examples.py                                  # docs tables against the source
```

`ovoscope.yml` installs the latest prerelease of `ovoscope`, then tests the checkout of this repository.

## Other checks on a pull request

- `opm-check.yml`: installs the `ovos` extra, then finds, imports and validates the pipeline plugins.
- `license_check.yml` and `pip_audit.yml`: the dependency licenses and known vulnerabilities.
- `repo-health.yml`: the required files and the version block.
- `release-preview.yml`: the next version from the pull request labels.

## Rules

- Target `dev`. A merge to `dev` publishes an alpha (`release_workflow.yml`).
- Use conventional commit titles. `conventional-label.yml` sets the labels from them.
- Do not edit `nebulento/version.py`.
- An entity registered as `<skill_id>:<name>_<md5>` must fill the slot `{name}` (`test/test_entity_dealias_regression.py`).
- `detach_skill` for `cal` must not remove the intents of `calendar` (`test/test_detach_skill_prefix.py`).
- Change the tables in `docs/` and `README.md` with the code. `docs/check_examples.py` compares many of their names and defaults with the source.
- Check these by hand: prose cells, numbers in the prose, the JSON settings blocks, the `Data it reads` and `Extra setting` columns, the `compare.py` rows, the template grammar table and the match result table in `docs/ovos-plugin.md`.
- The Python blocks of the docs use only strings that a test also uses. The same script checks this.

## Facts that are easy to miss

- `ovos-core` passes the plugin the section `intents.<plugin id>`, also when it is empty. The `intents.nebulento` fallback in `opm.py` applies only when code builds the class without `config`.
- The plugins read both the `padatious:*` messages and the `ovos.intent.*` and `ovos.entity.*` messages.
