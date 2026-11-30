# Iterative Deepening Search (IDDFS) on the 8-puzzle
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

def depth_limited(state, limit, path, moves, on_path):
    global expanded
    expanded += 1
    if state == GOAL:
        return moves
    if limit == 0:
        return None
    for name, nxt in neighbours(state):
        if nxt in on_path:          # avoid cycles along the current path
            continue
        on_path.add(nxt)
        res = depth_limited(nxt, limit - 1, path + [nxt], moves + [name], on_path)
        on_path.discard(nxt)
        if res is not None:
            return res
    return None

def iddfs(start, max_depth=30):
    global expanded
    for depth in range(max_depth + 1):
        expanded = 0
        res = depth_limited(start, depth, [start], [], {start})
        print(f"Depth limit {depth:2d}: nodes expanded = {expanded:6d}  "
              f"{'-> GOAL FOUND' if res is not None else ''}")
        if res is not None:
            return res
    return None

if __name__ == "__main__":
    start = (1, 2, 3,
             4, 0, 6,
             7, 5, 8)
    print("Start state:"); show(start)
    print("Goal state:"); show(GOAL)
    print()
    sol = iddfs(start)
    print("\nMoves:", " -> ".join(sol))
    print("Solution depth:", len(sol))

    start2 = (1, 2, 3, 5, 0, 6, 4, 7, 8)
    print("\n--- Second start state ---")
    show(start2)
    sol = iddfs(start2)
    print("\nMoves:", " -> ".join(sol))
    print("Solution depth:", len(sol))
