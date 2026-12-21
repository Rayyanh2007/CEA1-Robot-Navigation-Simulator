"""
CEA 1 - Robot Navigation Simulator

Group leader's roll number: 2026-EE-106
Members: 2026-EE-101, 2026-EE-104, 2026-EE-106
"""

import copy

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


# ===== Module 1: map loader and display =====

def load_map(rows):                                   # REQUIRED
    """Turn a list of strings into a list of lists.
    Raise ValueError if the rows have different lengths or contain
    a symbol other than  .  #  P  C
    """
    width = len(rows[0])
    grid = []
    for row in rows:
        if len(row) != width:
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
        letter = token[0]
        rest = token[1:]
        if letter not in "FLRPC":
            raise ValueError("unknown command: " + token)
        if rest == "":
            count = 1 if letter == "F" else 0
        elif rest.isdigit() and letter == "F":
            count = int(rest)
        else:
            raise ValueError("bad command: " + token)
        result.append((letter, count))
    return result


# ===== Module 3: mission executor =====

def run_mission(grid, start, commands, battery, turn_cost):   # REQUIRED
    """Run the commands on a COPY of grid and return the state dictionary
    with keys: row, col, dir, battery, packages, distance, status, log.
    Never raises an error: the problem is stored in state['status'].
    """
    g = copy.deepcopy(grid)
    row, col, d = start
    state = {"row": row, "col": col, "dir": d, "battery": battery,
             "packages": 0, "distance": 0, "status": "OK", "log": []}

    # accept either a string or an already-parsed list
    if isinstance(commands, str):
        try:
            commands = parse_commands(commands)
        except ValueError as e:
            state["status"] = "invalid command: " + str(e)
            return state

    for letter, n in commands:
        if letter == "F":
            for _ in range(n):
                dr, dc = MOVES[state["dir"]]
                nr = state["row"] + dr
                nc = state["col"] + dc
                if not (0 <= nr < len(g) and 0 <= nc < len(g[0])):
                    state["status"] = "stopped: edge of map"
                    state["log"].append("hit the edge at (%d,%d)" % (nr, nc))
                    return state
                if g[nr][nc] == "#":
                    state["status"] = "stopped: blocked by obstacle"
                    state["log"].append("obstacle at (%d,%d)" % (nr, nc))
                    return state
                if state["battery"] < 1:
                    state["status"] = "stopped: battery empty"
                    state["log"].append("no battery to move")
                    return state
                state["row"], state["col"] = nr, nc
                state["battery"] -= 1
                state["distance"] += 1
                state["log"].append("moved to (%d,%d), battery %d"
                                    % (nr, nc, state["battery"]))

        elif letter in "LR":
            if state["battery"] < turn_cost:
                state["status"] = "stopped: battery empty"
                state["log"].append("no battery to turn")
                return state
            i = DIRS.index(state["dir"])
            i = (i + 1) % 4 if letter == "R" else (i - 1) % 4
            state["dir"] = DIRS[i]
            state["battery"] -= turn_cost
            state["log"].append("turned %s, now facing %s"
                                % (letter, state["dir"]))

        elif letter == "P":
            r, c = state["row"], state["col"]
            if g[r][c] == "P":
                g[r][c] = "."
                state["packages"] += 1
                state["log"].append("picked up a package at (%d,%d)" % (r, c))
            else:
                state["log"].append("no package here")

        elif letter == "C":
            r, c = state["row"], state["col"]
            if g[r][c] == "C":
                state["battery"] = battery
                state["log"].append("recharged to %d" % battery)
            else:
                state["log"].append("no charger here")

    return state


# ===== Module 4: analysis (map, filter, lambda, sorted) =====

def all_cells(grid):
    """List of every (row, col) in the grid."""
    return [(r, c) for r in range(len(grid)) for c in range(len(grid[0]))]


def find_symbol(grid, symbol):
    """All cells holding the given symbol, found with filter + lambda."""
    return list(filter(lambda p: grid[p[0]][p[1]] == symbol, all_cells(grid)))


def sort_by_distance(cells, row, col):
    """Sort cells by Manhattan distance from (row, col), nearest first."""
    return sorted(cells, key=lambda p: abs(p[0] - row) + abs(p[1] - col))


def distances_to_target(grid, target):
    """Manhattan distance from every cell to the target, using map + lambda."""
    return list(map(lambda p: abs(p[0] - target[0]) + abs(p[1] - target[1]),
                    all_cells(grid)))


# ===== Module 5: route finder =====

def find_path(grid, start, target, visited=None):     # REQUIRED
    """Return a list of (row, col) cells from start to target, or None.
    Recursive depth-first search with backtracking and a visited set.
    """
    if visited is None:
        visited = set()
    if start == target:
        return [start]
    visited.add(start)
    r, c = start
    for dr, dc in ((-1, 0), (0, 1), (1, 0), (0, -1)):
        nr, nc = r + dr, c + dc
        if (0 <= nr < len(grid) and 0 <= nc < len(grid[0])
                and grid[nr][nc] != "#" and (nr, nc) not in visited):
            rest = find_path(grid, (nr, nc), target, visited)
            if rest is not None:
                return [start] + rest
    return None


def path_to_commands(cells, start_dir):               # REQUIRED
    """Turn a list of cells into a command string such as 'F2 R F1'."""
    delta_to_dir = {(-1, 0): "N", (0, 1): "E", (1, 0): "S", (0, -1): "W"}
    cmds = []
    facing = start_dir
    forward = 0
    for i in range(len(cells) - 1):
        r1, c1 = cells[i]
        r2, c2 = cells[i + 1]
        need = delta_to_dir[(r2 - r1, c2 - c1)]
        if need != facing:
            if forward > 0:
                cmds.append("F" + str(forward))
                forward = 0
            diff = (DIRS.index(need) - DIRS.index(facing)) % 4
            if diff == 1:
                cmds.append("R")
            elif diff == 3:
                cmds.append("L")
            else:
                cmds.extend(["R", "R"])
            facing = need
        forward += 1
    if forward > 0:
        cmds.append("F" + str(forward))
    return " ".join(cmds)


# ===== Main program =====

def print_state(grid, state):
    show_map(grid, state["row"], state["col"], state["dir"])
    print("Status:", state["status"])
    print("Position: (%d,%d) facing %s" % (state["row"], state["col"], state["dir"]))
    print("Battery:", state["battery"], " Packages:", state["packages"],
          " Distance:", state["distance"])
    print("Log:")
    for line in state["log"]:
        print("   ", line)


def main():
    """Menu that uses all five modules."""
    try:
        grid = load_map(MAP)                                    # Module 1
    except ValueError as e:
        print("Map error:", e)
        return
    start_cell = (START[0], START[1])

    while True:
        print("\n===== Robot Navigation Simulator =====")
        print("1. Show map")
        print("2. Run my own commands")
        print("3. Map analysis")
        print("4. Find route to target and run it")
        print("5. Quit")
        choice = input("Choose 1-5: ").strip()

        if choice == "1":
            show_map(grid, START[0], START[1], START[2])

        elif choice == "2":
            text = input("Commands (e.g. F3 R F2 P C): ")
            try:
                cmds = parse_commands(text)                     # Module 2
            except ValueError as e:
                print("Invalid command:", e)
                continue
            state = run_mission(grid, START, cmds, BATTERY, TURN_COST)  # Module 3
            print_state(grid, state)

        elif choice == "3":                                     # Module 4
            pk = find_symbol(grid, "P")
            ch = find_symbol(grid, "C")
            print("Packages, nearest first:", sort_by_distance(pk, START[0], START[1]))
            print("Chargers, nearest first:", sort_by_distance(ch, START[0], START[1]))
            d = distances_to_target(grid, TARGET)
            print("Farthest cell from target is %d steps away" % max(d))

        elif choice == "4":                                     # Module 5
            path = find_path(grid, start_cell, TARGET)
            if path is None:
                print("No path to the target.")
                continue
            route = path_to_commands(path, START[2])
            print("Route (%d cells): %s" % (len(path), route))
            state = run_mission(grid, START, route, BATTERY, TURN_COST)
            print_state(grid, state)
            if state["status"] != "OK":
                print("The route did not finish. Try a bigger battery:")
                state = run_mission(grid, START, route, 1000, TURN_COST)
                print("With battery 1000:", state["status"],
                      "ended at (%d,%d)" % (state["row"], state["col"]))

        elif choice == "5":
            print("Goodbye.")
            break
        else:
            print("Please type a number from 1 to 5.")


if __name__ == "__main__":
    main()