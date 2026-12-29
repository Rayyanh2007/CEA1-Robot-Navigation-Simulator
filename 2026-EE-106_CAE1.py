"""
CEA 1 - Robot Navigation Simulator (starter file)

Group leader's roll number: 2026-EE-106
Members: 2026-EE-101, 2026-EE-104, 2026-EE-106

1. Run get_my_map.py, type the leader's roll number, and paste the printed
   block (MAP, START, BATTERY, TURN_COST, TARGET) just below this comment.
   Do not edit the block.
2. Fill in the functions. Keep the names and arguments of the REQUIRED ones.
3. Rename this file to  <leader roll number>_CEA1.py  before submitting,
   for example  2023-EE-107_CEA1.py
"""

import copy
import sys

# ---------------- PASTE YOUR MAP BLOCK HERE ----------------

# MAP BLOCK:
# Roll number: 2026-EE-106
MAP = [
    ".........#",
    "...#..#...",
    "....#...#P",
    "##...P.#..",
    "..........",
    "P.....#...",
    "..#......#",
    "...CC.#...",
    "..###...#.",
]
START = (0, 0, 'E')        # (row, col, direction)
BATTERY = 50
TURN_COST = 1
TARGET = (8, 9)       # (row, col) for find_path

# -----------------------------------------------------------

DIRS = ["N", "E", "S", "W"]                       # clockwise order
MOVES = {"N": (-1, 0), "E": (0, 1), "S": (1, 0), "W": (0, -1)}

sys.setrecursionlimit(10000)          # find_path needs this on big maps


# ===== Module 1: map loader and display =====

def load_map(rows):                                   # REQUIRED
    """Turn a list of strings into a list of lists.
    Raise ValueError for an empty map, rows of different lengths
    or a symbol other than  .  #  P  C
    """
    if not rows or not rows[0]:
        raise ValueError("map is empty")
    grid = []
    for row in rows:
        if len(row) != len(rows[0]):
            raise ValueError("rows have different lengths")
        for ch in row:
            if ch not in ".#PC":
                raise ValueError("bad symbol: " + ch)
        grid.append(list(row))
    return grid


def show_map(grid, row, col, direction):
    """Print the map with the robot drawn as ^ > v <."""
    arrows = {"N": "^", "E": ">", "S": "v", "W": "<"}
    for r in range(len(grid)):
        line = ""
        for c in range(len(grid[r])):
            if r == row and c == col:
                line = line + arrows[direction]
            else:
                line = line + grid[r][c]
        print(line)


# ===== Module 2: command parser =====

def parse_commands(text):                             # REQUIRED
    """Turn 'f3  L p' into [('F', 3), ('L', 0), ('P', 0)].
    Raise ValueError for any invalid command.
    """
    result = []
    for token in text.upper().split():
        letter, rest = token[0], token[1:]
        if letter not in "FLRPC":
            raise ValueError("unknown command: " + token)
        if rest == "":
            count = 1 if letter == "F" else 0
        elif letter == "F" and rest.isdigit() and int(rest) > 0:
            count = int(rest)
        else:
            raise ValueError("bad command: " + token)
        result.append((letter, count))
    return result


# ===== Module 3: mission executor =====
# Helpers raise RuntimeError(status, reason); run_mission catches it.

def move_forward(grid, state, steps):
    """Move cell by cell, stopping at a wall, edge or empty battery."""
    for _ in range(steps):
        dr, dc = MOVES[state["dir"]]
        r, c = state["row"] + dr, state["col"] + dc
        inside = 0 <= r < len(grid) and 0 <= c < len(grid[0])
        if not inside or grid[r][c] == "#":
            raise RuntimeError("CRASH", "crashed at (%d,%d)" % (r, c))
        if state["battery"] < 1:
            raise RuntimeError("OUT_OF_BATTERY", "no battery to move")
        state["row"], state["col"] = r, c
        state["battery"] -= 1
        state["distance"] += 1
    return "moved %d, now at (%d,%d)" % (steps, state["row"], state["col"])


def turn(state, letter, turn_cost):
    """Turn 90 degrees left or right."""
    if state["battery"] < turn_cost:
        raise RuntimeError("OUT_OF_BATTERY", "no battery to turn")
    step = 1 if letter == "R" else -1
    state["dir"] = DIRS[(DIRS.index(state["dir"]) + step) % 4]
    state["battery"] -= turn_cost
    return "turned %s, now facing %s" % (letter, state["dir"])


def pick_up(grid, state):
    """Pick up the package on the current cell."""
    r, c = state["row"], state["col"]
    if grid[r][c] != "P":
        raise RuntimeError("ACTION_FAILED", "no package here")
    grid[r][c] = "."
    state["packages"] += 1
    return "picked up a package at (%d,%d)" % (r, c)


def charge(grid, state, full_battery):
    """Refill the battery on a charging station."""
    if grid[state["row"]][state["col"]] != "C":
        raise RuntimeError("ACTION_FAILED", "no charger here")
    state["battery"] = full_battery
    return "recharged to %d" % full_battery


def run_command(grid, state, command, battery, turn_cost):
    """Run one (letter, count) command and return its log line."""
    letter, count = command
    if letter == "F":
        return move_forward(grid, state, count)
    if letter in ("L", "R"):
        return turn(state, letter, turn_cost)
    if letter == "P":
        return pick_up(grid, state)
    return charge(grid, state, battery)


def run_mission(grid, start, commands, battery, turn_cost):   # REQUIRED
    """Run the commands on a COPY of grid and return the state dictionary.
    Never raises an error: the problem is stored in state['status'].
    """
    g = copy.deepcopy(grid)
    state = {"row": start[0], "col": start[1], "dir": start[2],
             "battery": battery, "packages": 0, "distance": 0,
             "status": "OK", "log": []}
    try:
        if isinstance(commands, str):
            commands = parse_commands(commands)
        for command in commands:
            line = run_command(g, state, command, battery, turn_cost)
            state["log"].append(line)
    except ValueError:
        state["status"] = "INVALID_COMMAND"
    except RuntimeError as e:
        state["status"] = e.args[0]
        state["log"].append(e.args[1])
    return state


# ===== Module 4: mission analysis (map, filter, lambda, sorted) =====

def energy_used(result, turn_cost):
    """Battery spent on moving and turning (charging does not reduce it)."""
    turns = list(filter(lambda s: s.startswith("turned"), result["log"]))
    return result["distance"] + turn_cost * len(turns)


def analyse_missions(results, turn_cost):
    """Return totals, successful missions and a ranking by energy used."""
    return {
        "distance": sum(map(lambda r: r["distance"], results)),
        "packages": sum(map(lambda r: r["packages"], results)),
        "energy": sum(map(lambda r: energy_used(r, turn_cost), results)),
        "successful": list(filter(lambda r: r["status"] == "OK", results)),
        "ranking": sorted(results, key=lambda r: energy_used(r, turn_cost)),
    }


# ===== Module 5: route finder =====

def find_path(grid, start, target, visited=None):     # REQUIRED
    """Return a list of (row, col) cells from start to target, or None.
    Recursive depth-first search with backtracking and a visited set.
    """
    if visited is None:
        visited = set()
    r, c = start
    if not (0 <= r < len(grid) and 0 <= c < len(grid[0])):
        return None
    if grid[r][c] == "#" or start in visited:
        return None
    if start == target:
        return [start]
    visited.add(start)
    for dr, dc in MOVES.values():
        rest = find_path(grid, (r + dr, c + dc), target, visited)
        if rest is not None:
            return [start] + rest
    return None


def turn_commands(facing, need):
    """Fewest turns to rotate from one direction to another."""
    diff = (DIRS.index(need) - DIRS.index(facing)) % 4
    return [[], ["R"], ["R", "R"], ["L"]][diff]


def path_to_commands(cells, start_dir):               # REQUIRED
    """Turn a list of cells into a command string such as 'F2 R F1'."""
    names = {move: name for name, move in MOVES.items()}
    cmds, facing, forward = [], start_dir, 0
    for (r1, c1), (r2, c2) in zip(cells, cells[1:]):
        need = names[(r2 - r1, c2 - c1)]
        if need != facing:
            if forward:
                cmds.append("F" + str(forward))
            cmds.extend(turn_commands(facing, need))
            facing, forward = need, 0
        forward += 1
    if forward:
        cmds.append("F" + str(forward))
    return " ".join(cmds)


# ===== Main program =====

def print_state(grid, state):
    """Show the final map and the mission result."""
    show_map(grid, state["row"], state["col"], state["dir"])
    print("Status:", state["status"])
    print("Position: (%d,%d) facing %s"
          % (state["row"], state["col"], state["dir"]))
    print("Battery:", state["battery"], " Packages:", state["packages"],
          " Distance:", state["distance"])
    print("Log:")
    for line in state["log"]:
        print("   ", line)


def run_and_record(grid, commands, history):
    """Run a mission, print it and save it in the history."""
    state = run_mission(grid, START, commands, BATTERY, TURN_COST)
    history.append(state)
    print_state(grid, state)


def run_route(grid, history):
    """Find a route to TARGET and run it."""
    path = find_path(grid, (START[0], START[1]), TARGET)
    if path is None:
        print("No path to the target.")
        return
    route = path_to_commands(path, START[2])
    print("Route:", route)
    run_and_record(grid, route, history)


def print_report(history):
    """Display the analysis of all missions run so far."""
    report = analyse_missions(history, TURN_COST)
    print("Missions:", len(history), " Successful:", len(report["successful"]))
    print("Total distance:", report["distance"],
          " Packages:", report["packages"], " Energy:", report["energy"])
    print("Ranking by energy used (lowest first):")
    for r in report["ranking"]:
        print("   ", energy_used(r, TURN_COST), r["status"])


def main():
    """Menu that uses all five modules."""
    try:
        grid = load_map(MAP)
    except ValueError as e:
        print("Map error:", e)
        return
    history = []
    while True:
        print("\n1.Show map  2.Run commands  3.Report  4.Find route  5.Quit")
        choice = input("Choose 1-5: ").strip()
        if choice == "1":
            show_map(grid, *START)
        elif choice == "2":
            run_and_record(grid, input("Commands (e.g. F3 R P C): "), history)
        elif choice == "3":
            print_report(history)
        elif choice == "4":
            run_route(grid, history)
        elif choice == "5":
            break
        else:
            print("Please type a number from 1 to 5.")


if __name__ == "__main__":
    main()
