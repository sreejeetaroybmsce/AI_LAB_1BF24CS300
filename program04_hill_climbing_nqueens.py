# Hill climbing (steepest ascent, random restarts) for N-Queens
import random

def conflicts(state):
    """Number of attacking pairs. state[col] = row of queen in that column."""
    n = len(state)
    c = 0
    for i in range(n):
        for j in range(i + 1, n):
            if state[i] == state[j] or abs(state[i] - state[j]) == j - i:
                c += 1
    return c

def best_neighbour(state):
    n = len(state)
    best, best_h = None, conflicts(state)
    for col in range(n):
        for row in range(n):
            if row == state[col]:
                continue
            nb = state[:]
            nb[col] = row
            h = conflicts(nb)
            if h < best_h:
                best, best_h = nb, h
    return best, best_h

def hill_climb(n):
    state = [random.randrange(n) for _ in range(n)]
    steps = 0
    while True:
        nb, h = best_neighbour(state)
        if nb is None:                 # no better neighbour: local optimum
            return state, steps
        state, steps = nb, steps + 1

def show(state):
    n = len(state)
    for r in range(n):
        print(" ".join("Q" if state[c] == r else "." for c in range(n)))

if __name__ == "__main__":
    random.seed(11)
    n = 8
    restarts = 0
    while True:
        s, steps = hill_climb(n)
        h = conflicts(s)
        print(f"Run {restarts + 1}: stopped after {steps} moves, conflicts = {h}")
        if h == 0:
            break
        restarts += 1
    print(f"\nSolved {n}-Queens after {restarts} restart(s)")
    print("State (row of queen in each column):", s)
    show(s)
