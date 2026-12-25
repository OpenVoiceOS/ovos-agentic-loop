# Loops

<!-- agent-hint
covers: the eight loops, how each one calls the brain, and their configuration keys
source: ovos_agentic_loop/react.py, ovos_agentic_loop/native_toolcall.py, ovos_agentic_loop/plan_execute.py, ovos_agentic_loop/reflexion.py, ovos_agentic_loop/self_ask.py, ovos_agentic_loop/critic.py, ovos_agentic_loop/chain_of_thought.py, ovos_agentic_loop/tree_of_thoughts.py, ovos_agentic_loop/factory.py
generated: no
verify: python3 docs/check_examples.py
see: toolboxes.md
-->

This page tells you what each loop does with a question, so that you can select one.

## What all loops share

- Each loop is a chat engine in the `opm.agents.chat` group. It returns one assistant message.
- The brain is a second chat engine, named by the `brain` key.
- Without a brain, the answer is `Error: no brain configured.`
- The instructions that the loops send to the brain are in English.
- A loop ignores the `tools` argument of its caller. It uses its own toolboxes.
- An error from the brain goes to the caller of the loop.

## Which loop

| Task | Loop |
| :--- | :--- |
| Answer with the help of tools | `ovos-native-toolcall-loop` with a brain that has native tool calls, else `ovos-react-loop` |
| Do several steps in order | `ovos-plan-execute-loop` |
| Try again when the first answer is weak | `ovos-reflexion-loop` |
| Join several facts that a search finds | `ovos-self-ask-loop` |
| Check the facts of an answer | `ovos-critic-loop` |
| Reason without tools | `ovos-chain-of-thought-loop` |
| Compare several ways to solve a problem | `ovos-tree-of-thoughts-loop` |

## Limits and other keys

Put a key in the section of its loop. All loops also read `brain`.

| Handler | Key | Default | Effect |
| :--- | :--- | :--- | :--- |
| `ovos-react-loop` | `max_iterations` | `10` | Tool-call cycles before the loop asks for the final answer |
| `ovos-native-toolcall-loop` | `max_iterations` | `10` | Tool-call cycles before the loop asks for a text answer |
| `ovos-plan-execute-loop` | `max_step_iterations` | `5` | Brain calls for one plan step |
| `ovos-plan-execute-loop` | `max_steps` | `10` | Plan steps that the loop does |
| `ovos-reflexion-loop` | `max_reflections` | `3` | Attempts before the loop returns the last answer |
| `ovos-reflexion-loop` | `max_iterations` | `10` | Tool-call cycles in one attempt |
| `ovos-self-ask-loop` | `max_follow_ups` | `8` | Follow-up turns before the loop asks for the final answer |
| `ovos-critic-loop` | `max_critique_rounds` | `2` | Rounds of check and revision |
| `ovos-chain-of-thought-loop` | `system_prompt` | `""` | Text that the loop puts before its instruction |
| `ovos-tree-of-thoughts-loop` | `n_branches` | `3` | Candidate steps for each branch |
| `ovos-tree-of-thoughts-loop` | `beam_width` | `2` | Branches that stay after each level |
| `ovos-tree-of-thoughts-loop` | `max_depth` | `4` | Levels before the loop asks for the answer |

Only the chain-of-thought loop reads `system_prompt`. For the other loops, set the system
prompt in the [memory section of the persona](opm-integration.md#system-prompt).

Four loops do not send that prompt with all their model calls:

- The plan-and-execute loop sends it only with the plan call.
- The reflexion loop sends it with the attempts, not with the judge and reflection calls.
- The CRITIC loop sends it only with the draft call.
- The tree-of-thoughts loop does not send it.

To send a text with each call, set `system_prompt` in the section of the brain.
`ovos-chat-openai-plugin` adds that text to each call.

## ReAct

`ovos-react-loop` gives the brain the tool list as text. The brain writes one tool call,
the loop runs it, and the loop sends the result back. See [ReAct loop](react-loop.md).
The pattern is from Yao et al. (2022).

## Native tool calls

`ovos-native-toolcall-loop` gives the toolboxes to the brain and reads structured tool
calls. It uses ReAct when the brain has no native tool support. See
[Native tool-call loop](native-toolcall-loop.md).

## Plan and execute

`ovos-plan-execute-loop` follows the plan-first pattern of Wang et al. (2023).

1. The loop sends the conversation and the tool list, and asks for a numbered plan.
2. A step is a line that starts with a number and `.` or `)`. Without such a line, the
   reply is the answer.
3. For each step, the loop runs a short ReAct cycle. The step ends at `STEP_RESULT:`, or
   at a reply without a tool call.
4. The loop sends the question and the step results, and asks for the final answer.

A step gets the plan and the earlier results. It does not get the conversation history.

## Reflexion

`ovos-reflexion-loop` follows Shinn et al. (2023).

1. The loop runs one ReAct attempt.
2. The brain judges the answer as `SATISFACTORY` or `UNSATISFACTORY`.
3. A satisfactory answer is the result.
4. Else the brain writes a short reflection. The next attempt gets all reflections in a
   system message.

After `max_reflections` attempts, the loop returns the last answer.

## Self-ask

`ovos-self-ask-loop` follows Press et al. (2022). The brain writes `Follow up:` with one
question, or `Tool:` and `Tool Input:` to name a tool. The loop sends the result back as
`Intermediate answer:`. The reply that has `So the final answer is:` ends the loop. A
reply that has none of these lines is also the answer.

The loop gives a tool one text, as the argument `query`, `q` or `text`. For a `Follow up:`
line, it tries the first tool of each toolbox in order. Of the built-in tools, `web_search`
takes this argument. `get_current_datetime` takes no argument, and it also runs. Put the
web search toolbox first in `toolboxes`.

Without toolboxes, the loop has no search result to add to a follow-up question. The
reply of the brain is then the answer.

## CRITIC

`ovos-critic-loop` follows Gou et al. (2023).

1. The brain writes a draft answer.
2. Without toolboxes, the draft is the answer.
3. The brain writes one `CLAIM:`, `TOOL:` and `TOOL INPUT:` block for each claim to check.
4. The loop calls the tools and asks the brain to revise the draft with the results.

Steps 3 and 4 repeat up to `max_critique_rounds` times. They stop early when the reply
has `VERIFIED:` or no block. The check gets the question and the draft, not the
conversation history. The loop gives a tool one text, as the self-ask loop does.

## Chain of thought

`ovos-chain-of-thought-loop` makes one call. Its instruction asks for numbered reasoning
steps and a `FINAL ANSWER:` line, after Wei et al. (2022) and Kojima et al. (2022). The
loop returns the text after `FINAL ANSWER:`, or the full reply when the line is absent.

## Tree of thoughts

`ovos-tree-of-thoughts-loop` does the breadth-first search of Yao et al. (2023). It uses
only the last user message.

1. For each branch that stays, the brain writes `n_branches` candidate steps.
2. The brain gives each step a score from 0 to 10. A reply without a number counts as 5.
3. The `beam_width` best steps stay.
4. The first step that contains `ANSWER:` ends the search. The text after it is the answer.
5. After `max_depth` levels, the brain gets the best branch and writes the answer.

With the default limits, one question costs up to 43 brain calls.

## References

- Gou et al. (2023). CRITIC: Large Language Models Can Self-Correct with Tool-Interactive Critiquing. arXiv:2305.11738
- Kojima et al. (2022). Large Language Models are Zero-Shot Reasoners. arXiv:2205.11916
- Press et al. (2022). Measuring and Narrowing the Compositionality Gap in Language Models. arXiv:2210.03350
- Shinn et al. (2023). Reflexion: Language Agents with Verbal Reinforcement Learning. arXiv:2303.11366
- Wang et al. (2023). Plan-and-Solve Prompting: Improving Zero-Shot Chain-of-Thought Reasoning by Large Language Models. arXiv:2305.04091
- Wei et al. (2022). Chain-of-Thought Prompting Elicits Reasoning in Large Language Models. arXiv:2201.11903
- Yao et al. (2022). ReAct: Synergizing Reasoning and Acting in Language Models. arXiv:2210.03629
- Yao et al. (2023). Tree of Thoughts: Deliberate Problem Solving with Large Language Models. arXiv:2305.10601

---
[← Prev](index.md) · [Home](index.md) · [Next →](react-loop.md)
