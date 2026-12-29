"""
CEA 1 - Robot Navigation Simulator (starter file)

Group leader's roll number: 2026-EE-106
Members:  Aleema Zahid 2026-EE-106, Hira Yaseen 2026-EE-101, Rayyan Haroon 2026-EE-104
1. Run get_my_map.py, type the leader's roll number, and paste the printed
   block (MAP, START, BATTERY, TURN_COST, TARGET) just below this comment.
   Do not edit the block.
2. Fill in the functions. Keep the names and arguments of the REQUIRED ones.
3. Rename this file to  <leader roll number>_CEA1.py  before submitting,
   for example  2023-EE-107_CEA1.py
"""

# ---------------- PASTE YOUR MAP BLOCK HERE ----------------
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
#-----------------------------------------------------------


# ===== Module 1: map loader and display =====

def load_map(rows):                                   # REQUIRED
    """Turn a list of strings into a list of lists.
    Raise ValueError if the rows have different lengths or contain
    a symbol other than  .  #  P  C
    """
    grid=[]
    for row in rows:
        if len(row)!=len(rows[0]):
            raise ValueError("Rows have different length")
        for symbol in row:
            if symbol not in ".#PC":
                raise ValueError("Unknown symbol on the map")
        grid.append(list(row))
    return grid


def show_map(grid, row, col, direction):
    """Print the map with the robot drawn as ^ > v <."""
       # used to draw the map on the screen with a robot on it
       # row,col tells where the robot is and drections tells where it faces
       # what we're doing is that we check every row,if the robot's in that 
       # row,then we draw the arrow and then print it
    arrows={"N":"^","E":">","W":"<","S":"v"}
    for i in range(len(grid)):
        # iterating through the list of rows(i.e the grid) to get to each row
        line=list(grid[i])  # the real map remains same as this is a copy
        # i is the row number
        if i==row: #is this the row where the robot is?
            line[col]=arrows[direction] 
            #It replaces the symbol in the robot's column with the arrow for 
            # its direction, on the copy
        print("".join(line))
            
# ===== Module 2: command parser =====

def parse_commands(text):                             # REQUIRED
    """Turn 'f3  L p' into [('F', 3), ('L', 0), ('P', 0)].
    Raise ValueError for any invalid command.
    """
    commands=[]
#.split turns string into list
# .split(" ") with a space inside. That cuts at every space and gives many 
# empty spaces
# thats why we use .split()
    for word in text.upper().split():
        letter=word[0]
        number=word[1:]
        if letter=="F":
            if number=="":
                amount=1
            elif number.isdigit() and int(number)>0:
                amount=int(number)
            else:
                raise ValueError()
        elif letter in "LRPC" and number=="":
            amount=0
        else:
            raise ValueError()
        commands.append((letter,amount))
    return commands


# ===== Module 3: mission executor =====

def turn(state,letter,turn_cost):
    """Turns the robot left or right and uses battery."""
    # we're making this function because the pdf says that each function does
    # its own job,it only turns the robot and uses battery to turn
    # it acts as a helper for run_mission
    if state["battery"]<turn_cost:
        raise RuntimeError("OUT_OF_BATTERY")
    order="NESW"  # the directions are clockwise
    i=order.index(state["dir"]) # it tells which way the robot is facing
    if letter=="R":
        i+=1
    else:
        i-=1
    state["dir"]=order[i%4]
    # (%4) is the remainder, and it keeps us going round the circle.
    # After W (3) comes 4, and 4 % 4 is 0, which is N again.
    state["battery"]-=turn_cost 
    # if we wrote only state["battery"]-turn_cost,we would'nt be saving that value
    # a - b only calculates; a -= b calculates and save
    
def move(state,board,steps):
    """ Moves forward one square at a time"""
    moves={"N":(-1,0),"E":(0,1),"S":(1,0),"W":(0,-1)}
    dr,dc=moves[state["dir"]]
    for step in range(steps):
        r=state["row"]+dr
        c=state["col"]+dc
        # r, c is the square the robot wants to step on. We check it before moving.
        if not (0<=r<len(board) and 0<=c<len(board[0])) or board[r][c]=="#":
        # It means: "if the square is off the map, or is a wall"
            raise RuntimeError("CRASH")
        if state["battery"]<1:
            raise RuntimeError("OUT_OF_BATTERY")
        state["row"]=r
        state["col"]=c
        state["battery"]-=1
        state["distance"]+=1
# Next is the pick and charge
def act(state,board,letter,battery):
    """Pick up a package or charge the battery."""
    # battery here is the starting battery, which charging refills to.
    r=state["row"]
    c=state["col"]
    if letter=="P" and board[r][c]=="P":
        state["packages"]+=1
        board[r][c]="."
    elif letter=="C" and board[r][c]=="C":
        state["battery"]=battery
    else:
        raise RuntimeError("ACTION_FAILED")
# we make the execute function to keep functions short 
# in this way run_mission prepares the mission and execute carries out the orders
def execute(state,board,orders,battery,turn_cost):
    """Carry out the orders and stop at the first problem"""
    for letter,amount in orders:
        try:
            if letter=="F":
                move(state,board,amount)
            elif letter in "LR":
                turn(state,letter,turn_cost)
            else:
                act(state,board,letter,battery)
            state["log"].append(letter+str(amount))
        except RuntimeError as problem:
            state["status"]=str(problem)
            return
# execute function return nothing,the dictionary is changed directly;so run_mission sees the changes


def run_mission(grid, start, commands, battery, turn_cost):   # REQUIRED
    """Run the command string on a COPY of grid and return the state dictionary
    with keys: row, col, dir, battery, packages, distance, status, log.
    Never raise an error: store the problem in state['status'].
    """
    row,col,direction=start
    state={"row":row,"col":col,"dir":direction,"battery":battery,"packages":0,"distance":0,"status":"OK","log":[]}
    #"dir"	direction
    #"battery"	battery
    #"packages"	0 (nothing picked up yet)
    #"distance"	0 (not moved yet)
    #"status"	"OK" (no problem yet)
    #"log"	[] (empty diary) (tells what did the robot do step by step)
    try:
        orders=parse_commands(commands)
    except ValueError:
        state["status"]="INVALID_COMMAND"
        return state
    # the run_mission should not change the map,so we make a copy called board
    # in this way the for loop wouldnt change the map
    board=[]
    for line in grid:
        board.append(list(line))
    execute(state,board,orders,battery,turn_cost)
    return state
            
                
# ===== Module 4: analysis (names are your choice) =====
# Use map, filter, lambda and sorted with a key.
def energy_used(result, turn_cost):
    """Return the battery spent on one mission."""
    # we're making this function to find how much battery one trip used
    # filter keeps only the turns (L and R) from the log
    turns=list(filter(lambda entry: entry[0] in "LR", result["log"]))
    # walking costs 1 per square, and each turn costs turn_cost
    return result["distance"]+turn_cost*len(turns)


def analyse(results, turn_cost):
    """Return totals, successful missions and energy ranking."""
    # results is a list of many trips, each one is a state dictionary
    # map takes the distance out of every trip
    distances=list(map(lambda m: m["distance"], results))
    # filter keeps only the trips that succeeded
    good=list(filter(lambda m: m["status"]=="OK", results))
    # sorted arranges the trips from least energy to most energy
    # key tells sorted what to compare
    ranking=sorted(results, key=lambda m: energy_used(m, turn_cost))
    # we return all the answers together in a dictionary
    return {"missions":len(results), "total_distance":sum(distances),
            "successful":good, "ranking":ranking}

# ===== Module 5: route finder =====

def search(grid, cell, target, visited, path):
    """Try to reach the target from this cell."""
    r,c=cell
    # stop if off the map, a wall, or already visited
    if not (0<=r<len(grid) and 0<=c<len(grid[0])) or grid[r][c]=="#" or cell in visited:
        return False
    visited.add(cell)     # remember it, so we don't go in circles
    path.append(cell)     # take this step
    if cell==target:      # we reached the target
        return True
    # try the four neighbours: up, right, down, left
    for dr,dc in [(-1,0),(0,1),(1,0),(0,-1)]:
        # the function calls itself from the neighbour (recursion)
        if search(grid,(r+dr,c+dc),target,visited,path):
            return True
    path.pop()            # dead end, undo the step (backtracking)
    return False


def find_path(grid, start, target):
    """Return the cells from start to target, or None."""
    path=[]
    if search(grid,start,target,set(),path):
        return path
    return None


def path_to_commands(cells, start_dir):
    """Turn a list of cells into a command string such as 'F2 R F1'."""
    if not cells:          # no route, so no commands
        return ""
    # which direction each kind of step means
    steps={(-1,0):"N",(0,1):"E",(1,0):"S",(0,-1):"W"}
    commands=[]
    facing=start_dir
    count=0                # squares walked in a straight line
    # zip pairs each cell with the next one
    for a,b in zip(cells,cells[1:]):
        need=steps[(b[0]-a[0],b[1]-a[1])]
        if need!=facing:   # we have to turn
            if count>0:
                commands.append("F"+str(count))
            diff=("NESW".index(need)-"NESW".index(facing))%4
            commands+={1:["R"],2:["R","R"],3:["L"]}[diff]
            facing=need
            count=0
        count+=1
    if count>0:            # add the last straight walk
        commands.append("F"+str(count))
    return " ".join(commands)


# ===== Main program =====

def show_report(history):
    """Print the analysis of all missions run so far."""
    # a separate display function keeps main short
    report=analyse(history,TURN_COST)
    print("Missions:",report["missions"])
    print("Total distance:",report["total_distance"])
    print("Successful:",len(report["successful"]))
    # print trips from least energy to most energy
    for m in report["ranking"]:
        print(m["status"],"energy:",energy_used(m,TURN_COST))

# extra feature (mission history stored in a dictionary)
def show_history(history):
    """Print every mission stored in the history dictionary"""
    # history looks like {1:first result,2:second result}
    for number,result in history.items():
        print("Mission",number,result["status"],"battery",result["battery"])
def main():
    """Show a text menu that uses all five modules."""
    # turn our map into a list of lists (module 1)
    grid=load_map(MAP)
    # an empty dictionary to remember every mission, for analysis
    history={}
    choice=""
    # keep showing the menu until the user types 4
    while choice!="4":  # so we dont need to write an elif condition for "4"
    # this while condition will run as long as choice is not 4
        print("1 Run mission  2 Find route  3 Analysis  4 Quit 5 History")
        choice=input("Choose: ")
        # option 1: the user types commands and the robot runs them
        if choice=="1":
            text=input("Commands: ")
            result=run_mission(grid,START,text,BATTERY,TURN_COST)
            history[len(history)+1]=result     # key is the mission number
            print(result["status"],"battery left:",result["battery"])
            show_map(grid,result["row"],result["col"],result["dir"])
        # option 2: the robot finds its own route
        elif choice=="2":
            path=find_path(grid,START[:2],TARGET)  # only row and column
            if path is None:
                print("No route")
            else:
                print(path_to_commands(path,START[2]))
        # option 3: compare all the missions we have run
        elif choice=="3":
            show_report(list(history.values()))
        # option 5
        elif choice=="5":
            show_history(history)


# run the menu only when we run this file, not when it is imported
if __name__ == "__main__":
    main()
