# Toolboxes

<!-- agent-hint
covers: the six toolboxes, their tools, arguments, results, settings and safety limits
source: ovos_agentic_loop/tools/math.py, ovos_agentic_loop/tools/filesystem.py, ovos_agentic_loop/tools/shell.py, ovos_agentic_loop/tools/web.py, ovos_agentic_loop/tools/clock.py, ovos_agentic_loop/skills/toolbox.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: skill-md.md
-->

A toolbox is a plugin that gives tools to a loop. This page tells you what each built-in
tool does and which settings protect your machine.

## The toolboxes

Name a toolbox in the `toolboxes` list of the loop.

| Toolbox | Class | Tools |
| :--- | :--- | :--- |
| `ovos-math-tools` | `MathToolBox` | `evaluate_expression`, `unit_convert`, `statistics_summary`, `solve_equation` |
| `ovos-filesystem-tools` | `FileSystemToolBox` | `read_file`, `write_file`, `list_directory`, `search_in_files`, `find_files` |
| `ovos-shell-tools` | `ShellToolBox` | `run_command` |
| `ovos-web-search-tools` | `WebSearchToolBox` | `web_search` |
| `ovos-clock-tools` | `ClockToolBox` | `get_current_datetime` |
| `ovos-skill-md-toolbox` | `SkillMDToolBox` | one tool for each [SKILL.md file](skill-md.md) |

## Safety

A tool runs with the rights of the process that runs the loop. The filesystem, shell and
math toolboxes are not sandboxes. Load them only when you trust the model and its input.
Else run the process as a separate user or in a container.

## Settings

Put the settings of a toolbox in the section of the loop, under the toolbox name.

| Toolbox | Key | Default | Effect |
| :--- | :--- | :--- | :--- |
| `ovos-filesystem-tools` | `root_path` | `"."` | Base directory of the file tools. A `path` argument outside it is refused, but it is not a security boundary |
| `ovos-filesystem-tools` | `allow_write` | `true` | `false` turns `write_file` off |
| `ovos-shell-tools` | `allow_shell` | `false` | `run_command` runs commands only when `true` |
| `ovos-shell-tools` | `allowed_commands` | `[]` | A filter on how a command starts. It is not a security boundary |
| `ovos-shell-tools` | `max_timeout` | `120` | Upper limit in seconds for the `timeout` argument |
| `ovos-skill-md-toolbox` | `extra_skill_md_paths` | `[]` | More `SKILL.md` files to load |

This persona has file tools that do not write:

```json
{
  "name": "FileReader",
  "handlers": ["ovos-react-loop"],
  "ovos-react-loop": {
    "brain": "ovos-chat-openai-plugin",
    "ovos-chat-openai-plugin": {
      "api_url": "http://localhost:11434/v1",
      "model": "<model-name>",
      "allow_system_prompts": true
    },
    "toolboxes": ["ovos-filesystem-tools"],
    "ovos-filesystem-tools": {
      "root_path": "/srv/agent",
      "allow_write": false
    }
  }
}
```

## Arguments

| Tool | Argument | Default |
| :--- | :--- | :--- |
| `evaluate_expression` | `expression` | required |
| `unit_convert` | `value` | required |
| `unit_convert` | `from_unit` | required |
| `unit_convert` | `to_unit` | required |
| `statistics_summary` | `numbers` | required |
| `solve_equation` | `equation` | required |
| `read_file` | `path` | required |
| `write_file` | `path` | required |
| `write_file` | `content` | required |
| `list_directory` | `path` | required |
| `list_directory` | `pattern` | `"*"` |
| `search_in_files` | `pattern` | required |
| `search_in_files` | `path` | `"."` |
| `search_in_files` | `glob` | `"**/*"` |
| `find_files` | `glob` | required |
| `find_files` | `path` | `"."` |
| `run_command` | `command` | required |
| `run_command` | `cwd` | `"."` |
| `run_command` | `timeout` | `30` |
| `web_search` | `query` | required |
| `web_search` | `max_results` | `5` |

`get_current_datetime` has no arguments. The arguments of a `SKILL.md` tool are on
[its page](skill-md.md#the-tool).

## Math

`evaluate_expression` reads arithmetic with `+ - * / // % **` and these names:

```text
abs, round, sqrt, ceil, floor, log, log10, log2, exp, sin, cos, tan, asin, acos, atan,
atan2, degrees, radians, factorial, gcd, lcm, pi, e, tau, inf
```

It returns `result` and, on a failure, `error`. `round` takes one argument.

`solve_equation` solves an expression in `x` that equals zero, such as `x**2 - 4`. It
returns `solutions` and `method`. `method` is `symbolic` or `numeric`. The numeric method
looks for roots from -1000 to 1000, and it can miss some.

`statistics_summary` returns `count`, `mean`, `median`, `stdev`, `minimum`, `maximum` and
`total`. `stdev` is `null` for one number.

`unit_convert` converts between two units of one category. It returns `result`, `category`
and, on a failure, `error`. Unit names are not case-sensitive.

| Category | Unit names |
| :--- | :--- |
| length | `mm cm m km in inch ft foot feet yd yard mi mile miles nmi ly` |
| mass | `mg g kg t tonne oz lb lbs pound pounds stone ton` |
| volume | `ml l litre liter cl dl m3 cm3 mm3 tsp tbsp floz cup pt pint qt quart gal gallon` |
| time | `ns us ms s sec second seconds min minute minutes h hr hour hours d day days week weeks year years` |
| speed | `m/s mps km/h kph mph knot knots ft/s` |
| area | `mm2 cm2 m2 km2 ha hectare acre ft2 sqft yd2 mi2` |
| data | `bit byte b kb kib mb mib gb gib tb tib pb` |
| temperature | `c celsius °c f fahrenheit °f k kelvin` |

`b` is a byte, and `kb` is 1000 bytes. `ton` is the short ton of 907.18474 kg. `cup`, `pt`,
`qt` and `gal` are United States volumes.

## Filesystem

| Tool | Result |
| :--- | :--- |
| `read_file` | `content` and `path`. On a failure, `content` holds the error text |
| `write_file` | `success`, `path` and `message`. It makes the parent directories |
| `list_directory` | `entries` and `path` |
| `search_in_files` | `matches` with `file`, `line_number` and `line`, and `total`. `pattern` is a regular expression |
| `find_files` | `files` and `total` |

Files are read and written as UTF-8.

## Shell

`run_command` runs the command in the system shell. It returns `stdout`, `stderr`,
`returncode` and `success`. When a command runs longer than `timeout` seconds, the result
is a timeout error. With `allow_shell` off, the result is an error text and no command runs.

## Web search

`web_search` sends the query to DuckDuckGo. It needs the `web` extra, which installs
`duckduckgo-search`. It returns `results`, each with `title`, `url` and `snippet`, and the
`query`. Without the extra, the one result says that the package is not installed.

## Clock

`get_current_datetime` returns `iso`, `date`, `time` and `timezone` of the machine.

## Your own toolbox

A toolbox of yours works with the same `toolboxes` list. See
[Write a Tool Plugin](https://openvoiceos.github.io/beta-technical-manual/ai-agent-tool-plugin/).

---
[← Prev](native-toolcall-loop.md) · [Home](index.md) · [Next →](skill-md.md)
