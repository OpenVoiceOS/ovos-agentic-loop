# SKILL.md files

<!-- agent-hint
covers: the format of a SKILL.md file, how the toolbox finds it, and what the tool does
source: ovos_agentic_loop/skills/loader.py, ovos_agentic_loop/skills/toolbox.py, ovos_agentic_loop/base.py
generated: no
verify: python3 docs/check_examples.py
see: toolboxes.md
-->

The `ovos-skill-md-toolbox` toolbox makes one tool from each `SKILL.md` file. When the
tool runs, the body of the file is the system prompt of a second model call.

## The file

```markdown
---
name: unit-advisor
description: Use when the user asks which unit to use.
---
You are an advisor for units of measurement. Answer in one sentence.
```

- The file starts with a `---` line, and a second `---` line closes the header.
- `name` and `description` are necessary. A file without one of them is skipped.
- Write each header value on one line. The toolbox does not read nested or multi-line YAML.
- The tool name is `name` in lower case. Each run of other characters than `a-z` and `0-9`
  becomes one `_`, and `_` at the two ends is removed. `unit-advisor` becomes `unit_advisor`.
- Give each file its own name. Two files with one name give one tool.

## The tool

The tool takes `task`, which is necessary, and `context`, which is optional. The toolbox
sends the body as the system message and `task`, with `context`, as the user message. It returns `result`,
which is the reply, and `skill_used`, which is the `name` value from the header of the file.

`ovos-chat-openai-plugin` removes system messages unless `allow_system_prompts` is `true`.

## How the toolbox finds files

1. Entry points in the `opm.agents.skill_md` group. The value points to a text that holds
   the path of the file.
2. Each installed package that records a file with the name `SKILL.md`.
3. The paths in `extra_skill_md_paths`.

To declare a file, add an entry point:

```toml
[project.entry-points."opm.agents.skill_md"]
unit-advisor = "my_package:SKILL_MD_PATH"
```

```python
# my_package/__init__.py
import os

SKILL_MD_PATH = os.path.join(os.path.dirname(__file__), "SKILL.md")
```

Put `SKILL.md` in the package data, so that the installed package contains it.

## Limits

The toolbox lists no tool at load time. With the ReAct, native tool-call,
plan-and-execute and Reflexion loops, the model does not see the `SKILL.md` tools until a
tool lookup searches this toolbox. A persona file that lists only this toolbox gives a
ReAct loop no tool.

In Python, call `refresh_tools()` to list the tools:

```python
from ovos_agentic_loop.skills.toolbox import SkillMDToolBox

box = SkillMDToolBox({"extra_skill_md_paths": ["/path/to/SKILL.md"]})
box.refresh_tools()
engine.load_toolboxes([box])
engine.set_brain(brain)
```

`engine` is a loop, and `brain` is a chat engine.

The tool needs a brain. `ovos-react-loop` and `ovos-native-toolcall-loop` give their brain
to the toolbox. With another loop from a persona file, the tool fails. In Python, call
`set_brain()` on the loop.

The self-ask and CRITIC loops cannot call these tools, because a `SKILL.md` tool needs
the argument `task`.

---
[← Prev](toolboxes.md) · [Home](index.md) · [Next →](agents-md.md)
