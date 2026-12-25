# ovos-agentic-loop

<!-- agent-hint
covers: what the package does, how to install it, how to put a loop in a persona file, and the Python API
source: pyproject.toml, ovos_agentic_loop/factory.py, ovos_agentic_loop/base.py, ovos_agentic_loop/react.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This package gives an [OpenVoiceOS](https://github.com/OpenVoiceOS) persona eight agent loops.
A loop sends the question to a language model, which is the brain.
The loop returns one answer. Six of the loops also run the tools that the brain asks for.
The package also has six toolboxes and a memory plugin that reads `AGENTS.md` files.

## Install

```bash
uv pip install --prerelease=allow ovos-agentic-loop
```

The flag is necessary because the stable release does not build the brain from the
configuration and has no native tool-call loop.

The package has no language model. The examples use these packages:

```bash
# the persona service and a brain for OpenAI-compatible servers
uv pip install --prerelease=allow ovos-persona ovos-openai-plugin

# optional, for the web_search tool
uv pip install --prerelease=allow 'ovos-agentic-loop[web]'
```

The flag is also necessary here. The stable release of `ovos-persona` does not load chat
engine plugins, and the stable release of `ovos-openai-plugin` has none.

Install the packages in the environment that runs OpenVoiceOS, and restart OpenVoiceOS.

## Configuration

A persona file selects a loop. Save this file as `~/.config/ovos_persona/mathhelper.json`:

```json
{
  "name": "MathHelper",
  "handlers": ["ovos-react-loop"],
  "ovos-react-loop": {
    "brain": "ovos-chat-openai-plugin",
    "ovos-chat-openai-plugin": {
      "api_url": "http://localhost:11434/v1",
      "model": "<model-name>",
      "allow_system_prompts": true
    },
    "toolboxes": ["ovos-math-tools", "ovos-clock-tools"]
  }
}
```

Replace `<model-name>` with a model that your server serves.
`api_url` is the `/v1` base of the server. The brain adds `/chat/completions`.
Set `key` when your server needs an API key.
Set `allow_system_prompts` to `true`. The ReAct loop sends its tool list in a system
message, and the brain removes system messages unless this key is `true`.

The keys go in the section of the loop. The brain section and the toolbox sections go
inside it.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `brain` | `""` | Entry point name of the chat engine that the loop calls. Without a brain, the answer is `Error: no brain configured.` |
| `toolboxes` | `[]` | Entry point names of the toolboxes that the loop loads |
| `max_iterations` | `10` | Tool-call cycles of the ReAct, native tool-call and Reflexion loops |

Each other loop has its own limits, see [Loops](docs/loop-architectures.md).
To make a persona answer on a device, see
[Personas](https://openvoiceos.github.io/beta-technical-manual/personas/).

## Loops

| Handler | Loop | Tools |
| :--- | :--- | :--- |
| `ovos-react-loop` | ReAct: the brain writes each tool call as text | yes |
| `ovos-native-toolcall-loop` | Native tool calls, with ReAct as the fallback | yes |
| `ovos-plan-execute-loop` | Plan first, then do each step | yes |
| `ovos-reflexion-loop` | Answer, judge the answer, try again | yes |
| `ovos-self-ask-loop` | Split the question into follow-up questions | tools that take one text |
| `ovos-critic-loop` | Draft, check the claims, revise | tools that take one text |
| `ovos-chain-of-thought-loop` | One call that reasons step by step | no |
| `ovos-tree-of-thoughts-loop` | Beam search over reasoning steps | no |

## Safety

A toolbox gives the language model power over your machine.
The filesystem toolbox can write files, and writing is on by default.
The shell toolbox is off until you set `allow_shell` to `true`.
The filesystem, shell and math toolboxes are not sandboxes.
Load them only when you trust the model and its input, or isolate the process.
See [Toolboxes](docs/toolboxes.md).

## Use from Python

```python
from ovos_agentic_loop.react import ReActLoopEngine
from ovos_agentic_loop.tools.math import MathToolBox
from ovos_plugin_manager.templates.agents import AgentMessage, MessageRole

engine = ReActLoopEngine({
    "brain": "ovos-chat-openai-plugin",
    "ovos-chat-openai-plugin": {
        "api_url": "http://localhost:11434/v1",
        "model": "<model-name>",
        "allow_system_prompts": True,
    },
})
engine.load_toolboxes([MathToolBox()])

response = engine.continue_chat([
    AgentMessage(role=MessageRole.USER, content="What is 17 * 23 + sqrt(144)?")
])
print(response.content)
```

The text of the answer depends on the model.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Loops](docs/loop-architectures.md) | The eight loops, their model calls and their limits |
| [ReAct loop](docs/react-loop.md) | The prompt, how the loop reads a reply, and tool errors |
| [Native tool-call loop](docs/native-toolcall-loop.md) | The loop that uses the tool calls of the model |
| [Toolboxes](docs/toolboxes.md) | The tools, their arguments, their settings and their safety limits |
| [SKILL.md files](docs/skill-md.md) | How a `SKILL.md` file becomes a tool |
| [AGENTS.md memory](docs/agents-md.md) | A system prompt made from `AGENTS.md` files |
| [Personas, Python and plugins](docs/opm-integration.md) | Entry points, the Python API and your own loop |
| [Agentic loops in the OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/agentic-loop/) | How to choose a loop on an OVOS device |

## License

Apache 2.0. See [LICENSE](LICENSE).

## Credits

Developed by [TigreGotico](https://tigregotico.pt) for [OpenVoiceOS](https://openvoiceos.org).

Funded by [NGI0 Commons Fund](https://nlnet.nl/project/OpenVoiceOS) / [NLnet](https://nlnet.nl)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429),
through the European Commission's [Next Generation Internet](https://ngi.eu) programme.
