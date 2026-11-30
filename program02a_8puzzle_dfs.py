# 8-Puzzle using Depth First Search with a depth limit
GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)
MOVES = {"Up": -3, "Down": 3, "Left": -1, "Right": 1}

def neighbours(state):
    z = state.index(0)
    r, c = divmod(z, 3)
    for name, d in MOVES.items():
        if name == "Up" and r == 0: continue
        if name == "Down" and r == 2: continue
        if name == "Left" and c == 0: continue
        if name == "Right" and c == 2: continue
        s = list(state)
        s[z], s[z + d] = s[z + d], s[z]
        yield name, tuple(s)

def show(s):
    for i in range(0, 9, 3):
        print("  " + " ".join(str(x) if x else "_" for x in s[i:i+3]))

def dfs(start, limit):
    stack = [(start, [], [start])]
    seen_depth = {start: 0}
    expanded = 0
    while stack:
        state, moves, path = stack.pop()
        expanded += 1
        if state == GOAL:
            return moves, path, expanded
        if len(moves) == limit:
            continue
        # push in reverse so that "Up" is explored first
        for name, nxt in reversed(list(neighbours(state))):
            d = len(moves) + 1
            if nxt not in seen_depth or seen_depth[nxt] > d:
                seen_depth[nxt] = d
                stack.append((nxt, moves + [name], path + [nxt]))
    return None, None, expanded

if __name__ == "__main__":
    start = (1, 2, 3,
             0, 4, 6,
             7, 5, 8)
    print("Start state:"); show(start)
    print("Goal state:"); show(GOAL)
    moves, path, n = dfs(start, limit=12)
    if moves is None:
        print("No solution within the depth limit")
    else:
        print(f"\nSolution found with DFS (depth limit 12)")
        print("Moves:", " -> ".join(moves))
        print("Number of moves:", len(moves))
        print("Nodes expanded:", n)
        print("\nStates along the path:")
        for i, s in enumerate(path):
            print(f"Step {i}:"); show(s)
