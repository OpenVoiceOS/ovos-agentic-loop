# Personas, Python and plugins

<!-- agent-hint
covers: entry point names, how a persona calls a loop, the Python API and how to write a loop
source: pyproject.toml, ovos_agentic_loop/base.py, ovos_agentic_loop/factory.py, ovos_agentic_loop/react.py
generated: no
verify: python3 docs/check_examples.py
see: loop-architectures.md
-->

This page lists the names that you write in a configuration, and shows how to use or
extend the loops in Python.

## Entry points

| Group | Name | Class |
| :--- | :--- | :--- |
| `opm.agents.chat` | `ovos-react-loop` | `ReActLoopEnginePlugin` |
| `opm.agents.chat` | `ovos-native-toolcall-loop` | `NativeToolCallEnginePlugin` |
| `opm.agents.chat` | `ovos-plan-execute-loop` | `PlanAndExecuteEnginePlugin` |
| `opm.agents.chat` | `ovos-reflexion-loop` | `ReflexionEnginePlugin` |
| `opm.agents.chat` | `ovos-self-ask-loop` | `SelfAskEnginePlugin` |
| `opm.agents.chat` | `ovos-chain-of-thought-loop` | `ChainOfThoughtEnginePlugin` |
| `opm.agents.chat` | `ovos-critic-loop` | `CRITICEnginePlugin` |
| `opm.agents.chat` | `ovos-tree-of-thoughts-loop` | `TreeOfThoughtsEnginePlugin` |
| `opm.agents.toolbox` | `ovos-skill-md-toolbox` | `SkillMDToolBox` |
| `opm.agents.toolbox` | `ovos-filesystem-tools` | `FileSystemToolBox` |
| `opm.agents.toolbox` | `ovos-shell-tools` | `ShellToolBox` |
| `opm.agents.toolbox` | `ovos-web-search-tools` | `WebSearchToolBox` |
| `opm.agents.toolbox` | `ovos-clock-tools` | `ClockToolBox` |
| `opm.agents.toolbox` | `ovos-math-tools` | `MathToolBox` |
| `opm.agents.memory` | `ovos-agents-md-context-plugin` | `AgentsMDContextManager` |

## In a persona

`ovos-persona` creates each loop in `handlers` with the section of the same name. The
loop then reads `brain`, `toolboxes` and its limits from that section. It gives the brain
and each toolbox the subsection with their name.

A toolbox or a brain that does not load is not a startup error. An absent toolbox gives a
warning, and the loop runs without it. An absent brain gives the answer
`Error: no brain configured.`

A loop returns its answer when all its steps are complete. It does not stream while it
works. `ovos-persona` then speaks the answer line by line.

## System prompt

The default memory plugin of a persona takes a `system_prompt`. It goes at the top level
of the persona file, not in the loop section:

```json
{
  "name": "Helper",
  "handlers": ["ovos-react-loop"],
  "ovos-agents-short-term-memory-plugin": {
    "system_prompt": "You are a short and exact assistant."
  },
  "ovos-react-loop": {
    "brain": "ovos-chat-openai-plugin",
    "ovos-chat-openai-plugin": {
      "api_url": "http://localhost:11434/v1",
      "model": "<model-name>",
      "allow_system_prompts": true
    }
  }
}
```

## Python

`load_toolboxes()` replaces the toolboxes of a loop. `set_brain()` sets the brain to a
chat engine that you made.

```python
from ovos_agentic_loop.react import ReActLoopEngine
from ovos_agentic_loop.tools import ClockToolBox, WebSearchToolBox

engine = ReActLoopEngine({"max_iterations": 5})
engine.set_brain(brain)  # a ChatEngine instance
engine.load_toolboxes([ClockToolBox(), WebSearchToolBox()])
```

The classes of the eight loops are `ReActLoopEngine`, `NativeToolCallEngine`,
`PlanAndExecuteEngine`, `ReflexionEngine`, `SelfAskEngine`, `ChainOfThoughtEngine`,
`CRITICEngine` and `TreeOfThoughtsEngine`.

## Your own loop

Subclass `AgenticLoopEngine` from `ovos_agentic_loop.base`. It fills `self.toolboxes`
from the `toolboxes` key. Your class gets its brain and implements `continue_chat`:

```python
from ovos_agentic_loop.base import AgenticLoopEngine


class MyLoop(AgenticLoopEngine):
    def continue_chat(self, messages, session_id="default", lang=None,
                      units=None, tools=None):
        ...
```

Keep the `tools` argument, because a caller can pass it to any chat engine. Register the
class in your package:

```toml
[project.entry-points."opm.agents.chat"]
my-loop = "my_package:MyLoop"
```

---
[← Prev](agents-md.md) · [Home](index.md) · [Next →](index.md)
