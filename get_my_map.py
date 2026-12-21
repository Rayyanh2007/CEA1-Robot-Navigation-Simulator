

"""
get_my_map.py  -  CEA 1: Robot Navigation Simulator

Run this file, type the roll number of your GROUP LEADER exactly as it is on
your roll list (for example 2023-EE-107), and copy the block it prints to the
top of your program. The same roll number always gives the same map.
Do not edit the block.
"""

import random
from collections import deque


def params_from_roll(roll):
    digits = "".join(ch for ch in roll if ch.isdigit())
    if not digits:
        raise ValueError("roll number %r has no digits" % roll)
    r = int(digits[-2:])
    return {
        "rows": 8 + r % 5,
        "cols": 10 + r % 6,
        "battery": 20 + (r % 7) * 5,
        "turn_cost": 1 + r % 2,
    }


def reachable(grid, start):
    """Cells reachable from start (breadth-first search, 4 neighbours)."""
    rows, cols = len(grid), len(grid[0])
    seen = {start}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in seen:
                seen.add((nr, nc))
                queue.append((nr, nc))
    return seen


def build_config(roll):
    p = params_from_roll(roll)
    rows, cols = p["rows"], p["cols"]
    rng = random.Random(roll)
    while True:
        grid = [["." for _ in range(cols)] for _ in range(rows)]
        n_obstacles = int(rows * cols * 0.18)
        cells = [(r, c) for r in range(rows) for c in range(cols)]
        start = (0, 0)
        free_cells = [x for x in cells if x != start]
        rng.shuffle(free_cells)
        for r, c in free_cells[:n_obstacles]:
            grid[r][c] = "#"
        open_cells = [x for x in free_cells[n_obstacles:]]
        # 2 chargers and 3 packages on open cells
        for r, c in open_cells[:2]:
            grid[r][c] = "C"
        for r, c in open_cells[2:5]:
            grid[r][c] = "P"
        # target: the open cell farthest from the start (Manhattan), not a special cell
        plain = [x for x in open_cells[5:] if grid[x[0]][x[1]] == "."]
        target = max(plain, key=lambda x: abs(x[0] - start[0]) + abs(x[1] - start[1]))
        seen = reachable(grid, start)
        needed = [target] + open_cells[:5]
        if all(x in seen for x in needed):
            break
    direction = rng.choice(["E", "S"])
    return {
        "map": ["".join(row) for row in grid],
        "start": (start[0], start[1], direction),
        "battery": p["battery"],
        "turn_cost": p["turn_cost"],
        "target": target,
    }


def format_config(roll, cfg):
    lines = ["# Roll number: %s" % roll]
    lines.append("MAP = [")
    for row in cfg["map"]:
        lines.append('    "%s",' % row)
    lines.append("]")
    lines.append("START = %r        # (row, col, direction)" % (cfg["start"],))
    lines.append("BATTERY = %d" % cfg["battery"])
    lines.append("TURN_COST = %d" % cfg["turn_cost"])
    lines.append("TARGET = %r       # (row, col) for find_path" % (cfg["target"],))
    return "\n".join(lines) + "\n"



def main():
    roll = input("Group leader's roll number: ").strip()
    print()
    print(format_config(roll, build_config(roll)))


if __name__ == "__main__":
    main()