# AGENTS.md memory

<!-- agent-hint
covers: the memory plugin that makes a system prompt from AGENTS.md files and keeps session history
source: ovos_agentic_loop/context/agents_md.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: opm-integration.md
-->

The `ovos-agents-md-context-plugin` memory plugin puts the sections of `AGENTS.md` files
in the system prompt of a persona. It also keeps the history of each session.

## Persona file

Name the plugin in `memory_module`. Its settings go at the top level of the file.

```json
{
  "name": "ProjectAgent",
  "handlers": ["ovos-react-loop"],
  "memory_module": "ovos-agents-md-context-plugin",
  "ovos-agents-md-context-plugin": {
    "agents_md_sources": ["/srv/project/AGENTS.md"],
    "include_sections": ["Rules", "Style"]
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

The prompt is a system message, so set `allow_system_prompts` to `true`.

## Settings

| Key | Default | Effect |
| :--- | :--- | :--- |
| `agents_md_sources` | `["auto"]` | File paths, and `auto` for the files of installed packages |
| `include_sections` | `[]` | Heading texts to keep. An empty list keeps all sections |
| `system_prompt_prefix` | `""` | Text before the sections |

`auto` reads each file with the name `AGENTS.md` that an installed package records. Each
of these files then instructs your model. Give explicit paths when you want to control the
prompt. A path that is not a file is skipped.

The plugin does not read a `system_prompt` key.

## Sections

- Each heading line starts a section. The section ends at the next heading of any level.
- A line that starts with `#` and a space in a code block also counts as a heading.
- When one file has the same heading two times, only the later section stays.
- `include_sections` keeps a heading that contains one of the texts. The case does not
  matter.
- Each section that stays becomes `## <heading>` and its text.

The plugin builds the prompt at the first question and keeps it. In Python,
`invalidate_cache()` builds it again.

## History

The history of each session is in memory. The plugin does not shorten it, and a restart
erases it.

## Python

```python
from ovos_agentic_loop.context.agents_md import AgentsMDContextManager

memory = AgentsMDContextManager(
    {"agents_md_sources": [], "include_sections": ["Rules"]},
    extra_paths=["/srv/project/AGENTS.md"],
)
messages = memory.build_conversation_context("What are the rules?", session_id="s1")
```

`messages` holds the system prompt, the history of the session and the user message.
`update_history(messages, session_id)` records an exchange.

---
[← Prev](skill-md.md) · [Home](index.md) · [Next →](opm-integration.md)
