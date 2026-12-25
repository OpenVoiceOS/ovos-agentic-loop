# ReAct loop

<!-- agent-hint
covers: the ReAct system prompt, how the loop reads a reply, tool calls and tool errors
source: ovos_agentic_loop/react.py, ovos_agentic_loop/base.py
generated: no
verify: python3 docs/check_examples.py
see: toolboxes.md
-->

This page tells you what `ovos-react-loop` sends to the brain and how it reads the reply.
Use it when a model does not call your tools as you expect.

## One question

1. The loop collects the schema of each tool from its toolboxes.
2. When there is one tool or more, the loop puts its system prompt before the conversation.
3. The loop calls the brain.
4. A reply with `FINAL_ANSWER:` ends the loop. The text after it is the answer.
5. A reply with `Action:` and `Action Input:` is a tool call. The loop runs the tool.
6. The loop adds the reply and a user message `Observation: <result>`, then calls again.
7. A reply without a tool call is the answer as it is.

After `max_iterations` tool calls, the loop asks for the best `FINAL_ANSWER:` and returns
the reply.

Without tools, the loop adds no system prompt.

## The system prompt

`<tool schemas>` stands for the tool list as JSON.

```text
You have access to tools. On each turn you MUST choose one of:

1. Use a tool:
   Thought: <reason about what to do>
   Action: <tool_name>
   Action Input: <JSON object matching the tool's argument schema>

2. Give the final answer (only when you have enough information):
   Thought: <reason>
   FINAL_ANSWER: <your answer to the user>

Available tools (JSON schema):
<tool schemas>

Rules:
- Never skip the Thought line.
- Action Input MUST be valid JSON.
- Call only ONE tool per turn.
- After receiving an Observation, continue reasoning.
- Use FINAL_ANSWER: only once, as the last step.
```

Each entry of the tool list has `name`, `description`, `argument_schema` and
`output_schema`.

## How the loop reads a reply

- `FINAL_ANSWER:` is case-sensitive. The loop looks for it first. When a reply has both a
  final answer and an action, the final answer wins.
- The tool name is the first word after `Action:`.
- `Action Input:` must start a JSON object. The object can contain other objects.
- When the JSON is not valid, the reply counts as an answer without a tool call.

## Tool calls and errors

The loop asks the toolboxes in the order of `toolboxes`. The first toolbox that has the
tool runs it. The result goes to the brain as text.

| Case | The brain gets |
| :--- | :--- |
| No toolbox has the tool | `Error: tool '<name>' not found.` |
| The tool raises an error, or an argument is wrong | `Error: tool '<name>' failed: <error>` |

The brain can then call a tool again with other arguments.

The loop calls the tools directly, not over the messagebus.

---
[← Prev](loop-architectures.md) · [Home](index.md) · [Next →](native-toolcall-loop.md)
