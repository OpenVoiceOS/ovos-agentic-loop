# ovos-agentic-loop documentation

<!-- agent-hint
covers: the reading order of the pages
source: pyproject.toml, ovos_agentic_loop/base.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

A loop turns one language model into an agent that uses tools. A persona sees it as one
chat engine.

```mermaid
flowchart LR
    P[persona] -->|messages| L[loop]
    L -->|messages| B[brain: a chat engine]
    B -->|tool request| L
    L -->|call| T[toolbox]
    T -->|result| L
    L -->|one answer| P
```

*Diagram:* The persona sends messages to the loop. The loop calls the brain, runs the
tools that the brain asks for, and returns one answer. Two of the eight loops use no tools.

Install and first configuration are in the [README](../README.md).

| Page | What you get there |
| :--- | :--- |
| [Loops](loop-architectures.md) | The eight loops, their model calls and their limits |
| [ReAct loop](react-loop.md) | The prompt, how the loop reads a reply, and tool errors |
| [Native tool-call loop](native-toolcall-loop.md) | The loop that uses the tool calls of the model |
| [Toolboxes](toolboxes.md) | The tools, their arguments, their settings and their safety limits |
| [SKILL.md files](skill-md.md) | How a `SKILL.md` file becomes a tool |
| [AGENTS.md memory](agents-md.md) | A system prompt made from `AGENTS.md` files |
| [Personas, Python and plugins](opm-integration.md) | Entry points, the Python API and your own loop |
