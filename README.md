CEA 1 - Robot Navigation Simulator

A Python program that simulates a battery-powered robot on a grid map. The map is generated from the group leader's roll number by get_my_map.py.

Group leader's roll number: 2026-EE-106
Members: 2026-EE-101, 2026-EE-104, 2026-EE-106

Files
File	Purpose
2026-EE-106_CEA1.py	The program (named after the leader's roll number)
get_my_map.py	Instructor's map generator (run it to regenerate the map block for a roll number)
PROMPT_LOG.md	Log of every AI prompt used: prompt, test, result, notes
How to run
python 2026-EE-106_CEA1.py

A menu appears:

Show map
Run my own commands (e.g. F3 R F2 P C)
Map analysis
Find route to target and run it
Quit
Commands
Command	Meaning
F / Fn	Move forward 1 / n cells
L, R	Turn left / right (costs TURN_COST battery)
P	Pick up a package on the current cell
C	Recharge on a charger cell

Map symbols: . free, # obstacle, P package, C charger.

Modules:

Map loader and display - load_map, show_map
Command parser - parse_commands
Mission executor - run_mission (works on a copy of the grid, never raises, reports problems in state['status'])
Analysis - find_symbol, sort_by_distance, distances_to_target (uses map, filter, lambda, sorted)
Route finder - find_path (recursive DFS with backtracking and a visited set), path_to_commands
Assumptions (check against the handout)
A forward step costs 1 battery per cell.
C on a charger refills the battery to its starting value.
Only F takes a number; L3 or P2 is invalid.
P on an empty cell is logged, not treated as an error.
find_path returns a valid route, not necessarily the shortest.
Map for this group

Generated with get_my_map.py for roll number 2026-EE-106: 9 rows x 10 columns, start (0, 0) facing East, battery 50, turn cost 1, target (8, 9), 3 packages, 2 chargers.

Not hard-coded

Nothing in the program depends on this particular map. Sizes, start, battery, turn cost and target all come from the map block at the top (MAP, START, BATTERY, TURN_COST, TARGET). Replace the block with the block for any other roll number and every module still works.