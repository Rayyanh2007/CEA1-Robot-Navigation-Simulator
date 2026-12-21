# RoboCart - Robot Navigation Simulator

A Python simulator for a battery-powered robot that carries lab packages across a grid map. Group lab project (CEA 1, 3 members).

![Demo route](robocart_demo.png)

## Features
- Loads and validates the map, and draws the robot as `^ > v <`
- Checks the whole command string before running it
- Runs missions on a copy of the map and reports why they fail
- Analyses missions: totals, successes and ranking by energy used
- Finds a route with recursive depth-first search

## Requirements
Python 3, standard library only.

## Run
```bash
python 2026-EE-106_CEA1.py
```

Menu: `1` show map, `2` run commands, `3` mission report, `4` find route, `5` quit.

## Commands
| Command | Meaning | Battery cost |
|---|---|---|
| `F<n>` | Move forward n cells (`F` means `F1`) | 1 per cell |
| `L` / `R` | Turn 90 degrees | Turn cost |
| `P` | Pick up a package | 0 |
| `C` | Recharge at a charger | 0 |

Example: `F2 R F5 R F2 P R R F3 R F2 C`

## Map symbols
`.` free, `#` wall, `P` package, `C` charger

## Mission status
`OK`, `INVALID_COMMAND`, `CRASH`, `OUT_OF_BATTERY`, `ACTION_FAILED`

## Limitations
- The route found is not always the shortest, and it does not plan battery use or charging stops.
- Very large maps could exceed Python's recursion limit.

## AI assistance
Claude (by Anthropic) was used to review and rewrite parts of the code and to help with documentation. See `PROMPT_LOG.md`.
