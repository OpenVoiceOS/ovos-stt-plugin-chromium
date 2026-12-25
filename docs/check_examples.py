#!/usr/bin/env python3
"""Compare the tables and values in the documentation with the source.

Reads the source as text and AST. Imports nothing from the package.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEADERS = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE",
           "nl-NL", "da-DK", "kab", "hi-IN", "bn-IN", "mwr"]

errors = []


def check(label, documented, actual):
    print(f"compare {label}")
    if documented != actual:
        errors.append(f"{label}: documented {documented!r}, source {actual!r}")


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def rows(text, header):
    """Cells of each row of the table whose header row starts with `header`."""
    lines = text.split(header, 1)[1].splitlines()[2:]
    out = []
    for line in lines:
        if not line.startswith("|"):
            break
        out.append([c.strip().strip("`") for c in line.strip("|").split("|")])
    return out


source = read("ovos_stt_plugin_chromium/__init__.py")
tree = ast.parse(source)
project = tomllib.loads(read("pyproject.toml"))["project"]
readme = read("readme.md")
index = read("docs/index.md")
languages = read("docs/languages.md")
python_page = read("docs/python.md")

table = next(ast.literal_eval(n.value) for n in tree.body
             if isinstance(n, ast.Assign) and n.targets[0].id == "_lang")
names = {code: f"{lang} ({region})"
         for lang, data in table.items() for region, code in data}
plugin = next(n for n in tree.body
              if isinstance(n, ast.ClassDef) and n.name == "ChromiumSTT")
methods = {n.name: n for n in plugin.body if isinstance(n, ast.FunctionDef)}

# configuration keys and defaults
defaults = {}
for node in ast.walk(plugin):
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr == "get"
            and ast.unparse(node.func.value) == "self.config"):
        key = node.args[0].value
        defaults[key] = node.args[1].value if len(node.args) > 1 else None
key_rows = rows(readme, "| Key | Default | Effect |")
check("configuration keys", sorted(r[0] for r in key_rows), sorted(defaults))
for key, default, _ in key_rows:
    if defaults.get(key) is not None:
        check(f"default of {key}", default, json.dumps(defaults[key]))

# mycroft.conf block
block = json.loads(re.search(r"```json\n(.*?)```", readme, re.S)[1])["stt"]
entry = project["entry-points"]["opm.stt"]
check("stt module", [block["module"]], list(entry))
for key, value in block[block["module"]].items():
    check(f"mycroft.conf value of {key}", value, defaults.get(key, "no such key"))

# entry points and class
check("plugin class", list(entry.values()),
      [f"ovos_stt_plugin_chromium:{plugin.name}"])
config_entry = project["entry-points"]["opm.stt.config"]
check("config entry point named in languages.md",
      re.search(r"entry point `([^`]+)`", languages)[1], list(config_entry)[0])
for name in ("execute", "transcribe"):
    args = methods[name].args
    values = [None] * (len(args.args) - len(args.defaults)) + args.defaults
    signature = ", ".join(
        a.arg if d is None else f"{a.arg}={ast.unparse(d)}"
        for a, d in zip(args.args, values) if a.arg != "self")
    check(f"signature of {name}",
          re.search(rf"\| `{name}\(([^)]*)\)` \|", python_page)[1], signature)

# configuration entry values
meta = next(n for n in ast.walk(tree) if isinstance(n, ast.Dict)
            and any(isinstance(k, ast.Constant) and k.value == "priority"
                    for k in n.keys))
meta = {k.value: v.value for k, v in zip(meta.keys, meta.values)
        if isinstance(v, ast.Constant)}
fields = dict(rows(languages, "| Field | Value |"))
check("meta.priority", fields["meta.priority"], json.dumps(meta["priority"]))
check("meta.offline", fields["meta.offline"], json.dumps(meta["offline"]))
entry_node = next(n for n in ast.walk(tree) if isinstance(n, ast.Dict)
                  and any(isinstance(k, ast.Constant) and k.value == "pfilter"
                          for k in n.keys))
entry_values = {k.value: v for k, v in zip(entry_node.keys, entry_node.values)}
check("configuration entry fields", sorted(fields),
      sorted([k for k in entry_values if k != "meta"]
             + [f"meta.{k.value}" for k in entry_values["meta"].keys]))
check("pfilter", fields["pfilter"], json.dumps(entry_values["pfilter"].value))
example = re.search(r"`meta\.display_name` \|.*for example `([^`]+)`",
                    languages)[1]
check("display_name example is in the source", example in names.values(), True)

# language table and counts
lang_rows = rows(languages, "| Language | Code | In the list |")
check("leader languages and their order", [r[1] for r in lang_rows], LEADERS)
for name, code, listed in lang_rows:
    check(f"{code} listed", listed, "yes" if code in names else "no")
    if code in names:
        check(f"{code} name", name, names[code])
for label, text in (("index.md", index), ("languages.md", languages)):
    check(f"code count in {label}",
          int(re.search(r"lists (\d+) (?:language )?codes", text)[1]),
          len(names))
check("codes written with an underscore",
      re.findall(r"`([a-z]+_[A-Z]+)`", languages),
      [c for c in names if "_" in c])

# dependency range and pinned release
opm = next(d for d in project["dependencies"]
           if d.startswith("ovos-plugin-manager"))
low, high = re.search(r">=([\d.]+),<([\d.]+)", opm).groups()
check("plugin manager range",
      re.search(r"`ovos-plugin-manager` ([\d.]+) or later, below ([\d.]+)\.\n",
                readme).groups(), (low, high))

version = read("ovos_stt_plugin_chromium/version.py")
parts = dict(re.findall(r"VERSION_(\w+) = (\d+)", version))
base = f"{parts['MAJOR']}.{parts['MINOR']}.{parts['BUILD']}"
pins = re.findall(r"ovos-stt-plugin-chromium==([\d.]+)a(\d+)",
                  readme + python_page)
check("pinned release line", sorted({p[0] for p in pins}), [base])
check("pinned alpha is not newer than the source",
      all(int(a) <= int(parts["ALPHA"]) for _, a in pins)
      or int(parts["ALPHA"]) == 0, True)

for error in errors:
    print(f"DIFF {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
