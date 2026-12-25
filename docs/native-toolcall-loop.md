# Native tool-call loop

<!-- agent-hint
covers: the loop that uses the structured tool calls of the model, and its ReAct fallback
source: ovos_agentic_loop/native_toolcall.py, ovos_agentic_loop/react.py
generated: no
verify: python3 docs/check_examples.py
see: react-loop.md
-->

This page tells you how `ovos-native-toolcall-loop` works and when it uses ReAct instead.

## When to use it

A chat engine can declare native tool support with the attribute `supports_tools`. The
brain then receives the toolboxes and returns structured tool calls. The loop sends no
tool prompt and reads no tool text.

`ovos-chat-openai-plugin` declares this support. With that brain, the loop always uses
native tool calls. For a model that cannot call tools, use `ovos-react-loop`.

A brain without `supports_tools` gets the [ReAct loop](react-loop.md).

## One question

1. The loop calls the brain with the conversation and the toolboxes.
2. A reply without tool calls is the answer.
3. Else the loop adds the reply to the messages.
4. The loop runs each tool call and adds one `tool` message with the result and the call id.
5. The loop calls the brain again.
6. After `max_iterations` cycles, the loop calls one more time without tools.

A tool error goes to the brain as the text that the [ReAct loop](react-loop.md#tool-calls-and-errors) uses.

## Persona file

```json
{
  "name": "Calculator",
  "handlers": ["ovos-native-toolcall-loop"],
  "ovos-native-toolcall-loop": {
    "brain": "ovos-chat-openai-plugin",
    "ovos-chat-openai-plugin": {
      "api_url": "http://localhost:11434/v1",
      "model": "<model-name>"
    },
    "toolboxes": ["ovos-math-tools"]
  }
}
```

---
[← Prev](react-loop.md) · [Home](index.md) · [Next →](toolboxes.md)
