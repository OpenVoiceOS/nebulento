#!/usr/bin/env python3
"""Compare the tables and Python blocks of the docs with the source.

Standard library only; the package is read as text and never imported.
"""
import ast
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def tree(path):
    return ast.parse(read(path))


def compare(what, documented, source):
    if documented != source:
        errors.append(f"{what}:\n  docs:   {documented}\n  source: {source}")
    size = len(source) if hasattr(source, "__len__") else 1
    print(f"compared {what}: {size}")


def table(path, first_header):
    """Rows of the table whose first header cell is *first_header*, backticks removed."""
    rows, inside = [], False
    for line in read(path).splitlines():
        cells = [c.strip().replace("`", "").replace("\\|", "|")
                 for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if not inside:
            inside = bool(cells) and cells[0] == first_header
        elif not cells:
            break
        elif set(cells[0]) - set("-"):
            rows.append(cells)
    if not rows:
        errors.append(f"{path}: no table starts with {first_header!r}")
    return rows


def classes(path):
    return {n.name: n for n in tree(path).body if isinstance(n, ast.ClassDef)}


def methods(cls):
    return {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}


def signature(func):
    args = func.args.args[1:]
    defaults = [None] * (len(args) - len(func.args.defaults)) + func.args.defaults
    return {a.arg: ast.unparse(d) if d else None for a, d in zip(args, defaults)}


opm = tree("nebulento/opm.py")
container = classes("nebulento/container.py")["IntentContainer"]
hierarchical = classes("nebulento/hierarchical.py")["HierarchicalIntentContainer"]
pipeline = classes("nebulento/opm.py")

# entry points
project = tomllib.loads(read("pyproject.toml"))["project"]
points = {k: v.split(":")[1] for k, v in project["entry-points"]["opm.pipeline"].items()}
compare("entry points", {r[0]: r[1] for r in table("docs/ovos-plugin.md", "Entry point")}, points)
flat = next(k for k, v in points.items() if v == "NebulentoPipeline")
compare("stage ids", {r[0]: r[1] for r in table("README.md", "Stage id")},
        {f"{flat}-{s}": f"conf_{k}" for s, k in (("high", "high"), ("medium", "med"), ("low", "low"))})

# settings keys and defaults
settings = {}
for node in ast.walk(opm):
    values = node.values if isinstance(node, ast.BoolOp) else [node]
    call = values[0]
    if (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and call.func.attr == "get"
            and ast.unparse(call.func.value) in ("self.config", "config or {}")):
        key = call.args[0].value
        default = call.args[1] if len(call.args) > 1 else values[-1]
        if isinstance(default, ast.Constant):
            settings[key] = str(default.value)
documented = {r[0]: r[1] for r in table("README.md", "Key")}
documented["domain_threshold"] = {r[0]: r[1] for r in table("docs/hierarchical-matching.md", "Argument")}["domain_threshold"]
compare("settings", documented, settings)

# strategies and the function each one calls
fuzz = tree("nebulento/fuzz.py")
members = [t.id for n in classes("nebulento/fuzz.py")["MatchStrategy"].body
           if isinstance(n, ast.Assign) for t in n.targets]
called = {}
for node in ast.walk(fuzz):
    if isinstance(node, ast.If) and ast.unparse(node.test).startswith("strategy == MatchStrategy."):
        returned = node.body[0].value
        call = returned.left if isinstance(returned, ast.BinOp) else returned
        called[ast.unparse(node.test).rsplit(".", 1)[1]] = ast.unparse(call.func)
compare("strategies", {r[0]: r[1].removesuffix(" ratio") for r in table("docs/strategies.md", "MatchStrategy value")},
        {m: called.get(m, "difflib.SequenceMatcher") for m in members})

# constructor arguments
for path, cls in (("docs/intent-api.md", container), ("docs/hierarchical-matching.md", hierarchical)):
    compare(f"{cls.name} arguments", {r[0]: r[1] for r in table(path, "Argument")},
            signature(methods(cls)["__init__"]))

# methods named in tables exist and take the named parameters
for path, cls, expect in (("docs/intent-api.md", container, 2), ("docs/hierarchical-matching.md", hierarchical, 1)):
    text = read(path)
    cells = re.findall(r"^\| `(\w+)\(([^)]*)\)` \|", text, re.M)
    if len(cells) < expect:
        errors.append(f"{path}: method table not found")
    for name, params in cells:
        if name not in methods(cls):
            errors.append(f"{path}: {cls.name} has no method {name}")
            continue
        given = [p.split("=")[0].strip() for p in params.split(",")]
        compare(f"{cls.name}.{name} parameters", given, list(signature(methods(cls)[name]))[:len(given)])

# result fields
result = next(n.value for n in ast.walk(methods(container)["match_fuzzy"]) if isinstance(n, ast.Yield))
compare("result fields", sorted(r[0] for r in table("docs/intent-api.md", "Field")),
        sorted(k.value for k in result.keys))

# bus messages
handlers = {}
for node in ast.walk(opm):
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.bus.on":
        topic = node.args[0]
        name = topic.value if isinstance(topic, ast.Constant) and isinstance(topic.value, str) else \
            "ovos." + ast.unparse(topic).split(".")[1].lower().replace("_", ".")
        handlers[name] = node.args[1].attr
compare("bus messages", {r[0]: r[1] for r in table("docs/ovos-plugin.md", "Message")}, handlers)

# apostrophes
apostrophes = next(n.value for n in tree("nebulento/bracket_expansion.py").body
                   if isinstance(n, ast.Assign) and n.targets[0].id == "_APOSTROPHES")
compare("apostrophe characters", re.findall(r"U\+[0-9A-F]{4}", read("docs/template-syntax.md")),
        [f"U+{ord(e.value):04X}" for e in apostrophes.elts])

# benchmark arguments and datasets
args = {}
for node in ast.walk(tree("benchmark/accuracy.py")):
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "parser.add_argument":
        args[f"accuracy.py {node.args[0].value}"] = next(
            k.value.value for k in node.keywords if k.arg == "default")
documented = {r[0]: r[1] for r in table("docs/benchmark.md", "Script argument")
              if r[0].startswith("accuracy.py")}
compare("accuracy.py arguments", documented, args)
datasets = next(ast.literal_eval(n.value) for n in tree("benchmark/dataset.py").body
                if isinstance(n, ast.Assign) and n.targets[0].id == "DATASETS")
compare("datasets", {r[0]: r[1] for r in table("docs/benchmark.md", "Name")}, datasets)

# Python blocks: syntax, imported names, method names, and inputs that the tests also use
tested = {n.value for f in (ROOT / "test").rglob("*.py") for n in ast.walk(ast.parse(f.read_text(encoding="utf-8")))
          if isinstance(n, ast.Constant) and isinstance(n.value, str)}
exported = {a.asname or a.name for n in tree("nebulento/__init__.py").body
            if isinstance(n, ast.ImportFrom) for a in n.names}
known = {"container": set(methods(container)) | {"registered_intents"},
         "engine": set(methods(hierarchical)) | {"domains"},
         "plugin": set(methods(pipeline["NebulentoPipeline"]))}
blocks = 0
for page in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
    for code in re.findall(r"^```python\n(.*?)^```", page.read_text(encoding="utf-8"), re.M | re.S):
        blocks += 1
        where = f"{page.relative_to(ROOT)} block {blocks}"
        try:
            parsed = ast.parse(code)
        except SyntaxError as e:
            errors.append(f"{where}: {e}")
            continue
        for node in ast.walk(parsed):
            if isinstance(node, ast.ImportFrom) and node.module in ("nebulento", "nebulento.opm"):
                names = exported if node.module == "nebulento" else set(pipeline)
                errors.extend(f"{where}: {node.module} has no {a.name}" for a in node.names if a.name not in names)
            elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
                if node.value.id in known and node.attr not in known[node.value.id]:
                    errors.append(f"{where}: {node.value.id} has no {node.attr}")
            elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value not in tested:
                if node.value not in exported and node.value not in {"name", "conf", "entities", "samples", "lang"}:
                    errors.append(f"{where}: no test uses the string {node.value!r}")
print(f"compared python blocks: {blocks}")
print("NOT_RUN: the printed values of the python blocks come from test assertions; this script imports no package")

for error in errors:
    print(f"FAIL {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
