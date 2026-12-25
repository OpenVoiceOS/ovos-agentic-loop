#!/usr/bin/env python3
"""Compare the tables and examples in the pages with the source.

Reads the source as text and AST and never imports the package.
Needs Python 3.11 or later for tomllib. Exits 1 on a difference.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "ovos_agentic_loop"
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
ERRORS = []


def tree(path):
    return ast.parse((ROOT / path).read_text(encoding="utf-8"))


def compare(what, documented, actual):
    print(f"compared {what}")
    if documented != actual:
        ERRORS.append(f"{what}\n  page:   {documented}\n  source: {actual}")


def table(page, *header):
    """Rows of the table of ``page`` that starts with these header cells."""
    lines = (ROOT / page).read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if [c.strip() for c in line.strip("|").split("|")][:len(header)] == list(header):
            rows = []
            for row in lines[i + 2:]:
                if not row.startswith("|"):
                    break
                rows.append([c.strip() for c in row.strip("|").split("|")])
            return rows
    ERRORS.append(f"{page}: no table with header {header}")
    return []


def ticks(cell):
    return re.findall(r"`([^`]*)`", cell)


def blocks(page, lang):
    return re.findall(rf"^```{lang}\n(.*?)^```", page.read_text(encoding="utf-8"), re.S | re.M)


def config_defaults(path):
    """``{key: default}`` of every ``self.config.get("key", default)`` call."""
    found = {}
    for node in ast.walk(tree(path)):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "get" and "self.config" in ast.unparse(node.func.value)
                and node.args and isinstance(node.args[0], ast.Constant)):
            default = node.args[1] if len(node.args) > 1 else ast.Constant(None)
            found[node.args[0].value] = ast.literal_eval(default)
    return found


project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
EPS = {group: {name: target.split(":") for name, target in names.items()}
       for group, names in project["entry-points"].items()}
CHAT, TOOLBOXES, MEMORY = (EPS[f"opm.agents.{g}"] for g in ("chat", "toolbox", "memory"))

# entry points
compare("entry point table",
        sorted((ticks(g)[0], ticks(n)[0], ticks(c)[0])
               for g, n, c in table("docs/opm-integration.md", "Group", "Name", "Class")),
        sorted((g, n, cls) for g, names in EPS.items() for n, (_, cls) in names.items()))
compare("README loop table", sorted(ticks(r[0])[0] for r in table("README.md", "Handler", "Loop")),
        sorted(CHAT))

# loop keys: each factory class has one base class, imported from one module
factory = tree("ovos_agentic_loop/factory.py")
module_of = {a.name: n.module.split(".")[-1] for n in factory.body
             if isinstance(n, ast.ImportFrom) for a in n.names}
base_of = {n.name: n.bases[0].id for n in factory.body if isinstance(n, ast.ClassDef)}
actual = []
for handler, (_, cls) in CHAT.items():
    module = module_of[base_of[cls]]
    keys = config_defaults(f"ovos_agentic_loop/{module}.py")
    if module == "native_toolcall":
        keys = config_defaults("ovos_agentic_loop/react.py")
    actual += [(handler, k, v) for k, v in keys.items() if k != "brain"]
documented = [(ticks(h)[0], ticks(k)[0], json.loads(ticks(d)[0]))
              for h, k, d, _ in table("docs/loop-architectures.md", "Handler", "Key", "Default")]
compare("loop key table", sorted(documented, key=str), sorted(actual, key=str))

shared = {**config_defaults("ovos_agentic_loop/react.py"),
          **config_defaults("ovos_agentic_loop/base.py")}
compare("README key table",
        {ticks(k)[0]: json.loads(ticks(d)[0]) for k, d, _ in table("README.md", "Key", "Default")},
        shared)

# toolboxes, their tools, arguments and settings
tools, args, settings = {}, [], []
for toolbox, (module, cls) in TOOLBOXES.items():
    path = module.replace(".", "/") + ".py"
    settings += [(toolbox, k, v) for k, v in config_defaults(path).items()]
    classes = {n.name: n for n in tree(path).body if isinstance(n, ast.ClassDef)}
    for call in ast.walk(tree(path)):
        if not (isinstance(call, ast.Call) and getattr(call.func, "id", "") == "AgentTool"):
            continue
        kw = {k.arg: k.value for k in call.keywords}
        if not isinstance(kw["name"], ast.Constant):
            continue  # SKILL.md tools take their names from files
        name = kw["name"].value
        tools.setdefault(toolbox, []).append(name)
        for field in classes[kw["argument_schema"].id].body:
            if not isinstance(field, ast.AnnAssign):
                continue
            default = field.value.args[0]
            required = isinstance(default, ast.Constant) and default.value is Ellipsis
            args.append((name, field.target.id,
                         "required" if required else ast.literal_eval(default)))
rows = table("docs/toolboxes.md", "Toolbox", "Class", "Tools")
compare("toolbox classes", sorted((ticks(t)[0], ticks(c)[0]) for t, c, _ in rows),
        sorted((t, cls) for t, (_, cls) in TOOLBOXES.items()))
compare("tool names", {ticks(t)[0]: sorted(ticks(n)) for t, _, n in rows if ticks(n)},
        {t: sorted(n) for t, n in tools.items()})
compare("tool arguments",
        sorted(((ticks(t)[0], ticks(a)[0], json.loads(ticks(d)[0]) if ticks(d) else d)
                for t, a, d in table("docs/toolboxes.md", "Tool", "Argument", "Default")), key=str),
        sorted(args, key=str))
compare("toolbox settings",
        sorted(((ticks(t)[0], ticks(k)[0], json.loads(ticks(d)[0]))
                for t, k, d, _ in table("docs/toolboxes.md", "Toolbox", "Key", "Default")), key=str),
        sorted(settings, key=str))

# math names and units
math_tree = tree("ovos_agentic_loop/tools/math.py")
assigned = {}
for node in ast.walk(math_tree):
    if isinstance(node, (ast.Assign, ast.AnnAssign)):
        target = node.targets[0] if isinstance(node, ast.Assign) else node.target
        if isinstance(target, ast.Name):
            assigned.setdefault(target.id, node.value)
names_block = blocks(ROOT / "docs/toolboxes.md", "text")[0]
compare("math names", sorted(re.findall(r"\w+", names_block)),
        sorted(k.value for k in assigned["_ALLOWED_FUNCS"].keys))
units = {c.value: sorted(u.value for u in v.keys)
         for c, v in zip(assigned["_UNIT_TABLE"].keys, assigned["_UNIT_TABLE"].values)}
units["temperature"] = sorted(ast.literal_eval(assigned["temp_aliases"]))
compare("unit table",
        {c: sorted(ticks(n)[0].split()) for c, n in table("docs/toolboxes.md", "Category", "Unit names")},
        units)

# memory plugin settings
compare("AGENTS.md memory settings",
        {ticks(k)[0]: json.loads(ticks(d)[0])
         for k, d, _ in table("docs/agents-md.md", "Key", "Default")},
        config_defaults("ovos_agentic_loop/context/agents_md.py"))

# ReAct system prompt
react = {n.targets[0].id: n.value for n in tree("ovos_agentic_loop/react.py").body
         if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}
prompt = react["_REACT_SYSTEM_PROMPT"].func.value.value.format(
    final_answer_token=react["_FINAL_ANSWER_TOKEN"].value)
compare("ReAct system prompt",
        blocks(ROOT / "docs/react-loop.md", "text")[0].strip(),
        prompt.replace("{tool_schemas}", "<tool schemas>").strip())

# examples: names in JSON, syntax of TOML and Python, imports from the package
for page in PAGES:
    rel = page.relative_to(ROOT)
    for block in blocks(page, "json"):
        persona = json.loads(block)
        unknown = [h for h in persona["handlers"] if h not in CHAT]
        for handler in persona["handlers"]:
            unknown += [t for t in persona.get(handler, {}).get("toolboxes", []) if t not in TOOLBOXES]
        memory = persona.get("memory_module")
        if memory and memory not in MEMORY:
            unknown.append(memory)
        compare(f"{rel}: names in the persona {persona['name']}", unknown, [])
    for block in blocks(page, "toml"):
        tomllib.loads(block)
    for block in blocks(page, "python"):
        for node in ast.walk(ast.parse(block)):
            if isinstance(node, ast.ImportFrom) and node.module.startswith("ovos_agentic_loop"):
                path = ROOT / node.module.replace(".", "/")
                path = path / "__init__.py" if path.is_dir() else path.with_suffix(".py")
                source = path.read_text(encoding="utf-8")
                missing = [a.name for a in node.names
                           if not re.search(rf"^(class {a.name}\b|from \S+ import .*\b{a.name}\b)", source, re.M)]
                compare(f"{rel}: import from {node.module}", missing, [])

for error in ERRORS:
    print(f"DIFFERENCE: {error}")
print(f"pages: {len(PAGES)}, differences: {len(ERRORS)}")
sys.exit(1 if ERRORS else 0)
