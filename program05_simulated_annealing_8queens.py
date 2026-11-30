# Simulated annealing for the 8-Queens problem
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

def show(state):
    n = len(state)
    for r in range(n):
        print(" ".join("Q" if state[c] == r else "." for c in range(n)))


import math, random

def simulated_annealing(n=8, t0=3.0, cooling=0.995, t_min=1e-3):
    state = [random.randrange(n) for _ in range(n)]
    cost = conflicts(state)
    t, it = t0, 0
    print(f"Initial state: {state}  cost = {cost}")
    while t > t_min and cost > 0:
        col = random.randrange(n)
        row = random.randrange(n)
        if row == state[col]:
            continue
        nb = state[:]
        nb[col] = row
        new_cost = conflicts(nb)
        delta = new_cost - cost
        if delta <= 0 or random.random() < math.exp(-delta / t):
            state, cost = nb, new_cost
        it += 1
        if it % 100 == 0:
            print(f"  iter {it:5d}  T = {t:.4f}  cost = {cost}")
        t *= cooling
    return state, cost, it, t

if __name__ == "__main__":
    random.seed(21)
    state, cost, it, t = simulated_annealing()
    print(f"\nFinished after {it} iterations, final temperature {t:.4f}")
    print("Final state:", state, " conflicts =", cost)
    show(state)
    print("Solution found!" if cost == 0 else "Stuck in a local minimum.")
