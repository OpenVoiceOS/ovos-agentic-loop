# AGENTS.md

`ovos-agentic-loop` gives OpenVoiceOS personas agent loops as chat engine plugins, with
toolboxes and an `AGENTS.md` memory plugin.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_agentic_loop/base.py` | `AgenticLoopEngine`, toolbox loading |
| `ovos_agentic_loop/react.py`, `native_toolcall.py` | ReAct loop and native tool-call loop |
| `ovos_agentic_loop/plan_execute.py`, `reflexion.py`, `self_ask.py` | Loops with plans, retries and follow-ups |
| `ovos_agentic_loop/critic.py`, `chain_of_thought.py`, `tree_of_thoughts.py` | Loops that check or compare reasoning |
| `ovos_agentic_loop/factory.py` | Classes that the entry points name |
| `ovos_agentic_loop/tools/` | Math, filesystem, shell, web search and clock toolboxes |
| `ovos_agentic_loop/skills/` | `SKILL.md` loader and toolbox |
| `ovos_agentic_loop/context/agents_md.py` | Memory plugin |
| `ovos_agentic_loop/version.py` | Version, written by the release workflow |
| `test/`, `test/end2end/` | Unit tests and the persona pipeline test |
| `examples/` | Example scripts and persona files. No test runs them |
| `docs/` | User documentation, start at `docs/index.md` |

## Setup and tests

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test/ -v            # .github/workflows/build-tests.yml, coverage.yml
.venv/bin/pytest test/end2end/ -v    # .github/workflows/ovoscope.yml
ruff check .                         # .github/workflows/lint.yml
python3 docs/check_examples.py       # pages against the code
```

`.github/workflows/opm-check.yml` imports each entry point and checks its interface.

## Rules that tests enforce

- Each loop accepts the `tools` argument (`test/test_continue_chat_tools_kwarg.py`).
- Each loop builds its brain from the `brain` key, as an instance with its own config
  section (`test/test_brain_from_config.py`).
- A tool that raises gives the ReAct loop an error text, and no other toolbox runs the
  call (`test/test_tool_error_observation.py`).
- `run_command` runs nothing unless `allow_shell` is `true` (`test/test_tools.py`).

## Docs

`docs/check_examples.py` compares the tables of entry points, keys, tools, arguments and
units with the source. Change the page when you change one of these in the code.
