# 8-Puzzle using Depth First Search (DFS)
# 0 represents the blank space.
import sys
sys.setrecursionlimit(200000)          # DFS can go deep (up to 181440 states)

start = [1, 2, 3,
         4, 0, 6,
         7, 5, 8]

goal = [1, 2, 3,
        4, 5, 6,
        7, 8, 0]

visited = set()                         # states already explored
path = []                               # states from start to goal
moves_done = []                         # moves used (UP, DOWN, LEFT, RIGHT)
nodes_expanded = 0

# Possible moves of the blank: UP, DOWN, LEFT, RIGHT
moves = [("UP", -1, 0), ("DOWN", 1, 0), ("LEFT", 0, -1), ("RIGHT", 0, 1)]


def show(state):
    for i in range(0, 9, 3):
        print("  " + " ".join(str(x) if x != 0 else "_" for x in state[i:i + 3]))


def dfs(state):
    global nodes_expanded
    state = tuple(state)                # lists cannot be stored in a set

    path.append(state)

    # Goal test
    if state == tuple(goal):
        return True

    # Avoid repeated states
    visited.add(state)
    nodes_expanded += 1

    # Find the blank space
    blank = state.index(0)
    row, col = divmod(blank, 3)

    for name, dr, dc in moves:
        new_row, new_col = row + dr, col + dc

        # Check the move stays inside the board
        if 0 <= new_row < 3 and 0 <= new_col < 3:
            new_blank = new_row * 3 + new_col

            # Copy the state and swap the blank with the neighbouring tile
            new_state = list(state)
            new_state[blank], new_state[new_blank] = new_state[new_blank], new_state[blank]

            if tuple(new_state) not in visited:
                moves_done.append(name)
                if dfs(new_state):      # recursive call
                    return True
                moves_done.pop()        # backtrack the move

    path.pop()                          # backtrack: remove state from the path
    return False


if __name__ == "__main__":
    print("Start state:")
    show(start)
    print("Goal state:")
    show(goal)

    if dfs(start):
        print("\nSolution Found")
        print("Number of moves :", len(moves_done))
        print("Nodes expanded  :", nodes_expanded)
        print("Moves           :", " -> ".join(moves_done))
        print("\nStates from start to goal:")
        for i, s in enumerate(path):
            print(f"Step {i}:")
            show(s)
    else:
        print("Solution Not Found")
