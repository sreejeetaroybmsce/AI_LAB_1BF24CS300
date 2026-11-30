# A* search on the 8-puzzle with two heuristics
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

import heapq

def misplaced(s):
    return sum(1 for i in range(9) if s[i] != 0 and s[i] != GOAL[i])

def manhattan(s):
    total = 0
    for i, v in enumerate(s):
        if v:
            g = GOAL.index(v)
            total += abs(i // 3 - g // 3) + abs(i % 3 - g % 3)
    return total

def a_star(start, h):
    tie = 0
    open_list = [(h(start), 0, tie, start)]
    parent = {start: (None, None)}
    g_cost = {start: 0}
    expanded = 0
    closed = set()
    while open_list:
        f, g, _, state = heapq.heappop(open_list)
        if state in closed:
            continue
        closed.add(state)
        expanded += 1
        if state == GOAL:
            path, moves = [], []
            while state is not None:
                path.append(state)
                p, m = parent[state]
                if m: moves.append(m)
                state = p
            return path[::-1], moves[::-1], expanded
        for name, nxt in neighbours(state):
            ng = g + 1
            if nxt not in g_cost or ng < g_cost[nxt]:
                g_cost[nxt] = ng
                parent[nxt] = (state, name)
                tie += 1
                heapq.heappush(open_list, (ng + h(nxt), ng, tie, nxt))
    return None, None, expanded

if __name__ == "__main__":
    start = (1, 5, 6,
             4, 3, 8,
             0, 7, 2)
    print("Start state:"); show(start)
    print("Goal state:"); show(GOAL)
    for name, h in (("Misplaced tiles", misplaced), ("Manhattan distance", manhattan)):
        path, moves, n = a_star(start, h)
        print(f"\nHeuristic: {name}")
        print("  Solution length :", len(moves))
        print("  Nodes expanded  :", n)
        print("  Moves           :", " ".join(moves))
        if h is manhattan:
            print("\nStep-by-step (g = cost so far, h = Manhattan, f = g + h):")
            for i, s in enumerate(path):
                print(f"Step {i}: g={i} h={h(s)} f={i + h(s)}")
                show(s)
