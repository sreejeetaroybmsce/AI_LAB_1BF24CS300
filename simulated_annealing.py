# Simulated Annealing for the N-Queens problem
# state[col] = row of the queen in that column.  Cost = number of attacking pairs.
import math
import random


def calculate_cost(state):
    n = len(state)
    cost = 0
    for i in range(n):
        for j in range(i + 1, n):
            # same row or same diagonal
            if state[i] == state[j] or abs(state[i] - state[j]) == abs(i - j):
                cost += 1
    return cost


def random_neighbour(state):
    # move one randomly chosen queen to a different random row
    n = len(state)
    neighbour = state[:]
    col = random.randrange(n)
    row = random.choice([r for r in range(n) if r != state[col]])
    neighbour[col] = row
    return neighbour


def simulated_annealing(n, T=1000, alpha=0.95, T_min=0.1):
    current_state = [random.randrange(n) for _ in range(n)]      # initial state
    current_cost = calculate_cost(current_state)
    print(f"Initial state: {current_state}  cost = {current_cost}")

    iteration = 0
    # repeat until goal is found or temperature is low
    while current_cost != 0 and T > T_min:
        neighbour = random_neighbour(current_state)
        neighbour_cost = calculate_cost(neighbour)
        delta = neighbour_cost - current_cost                    # change in cost

        if delta < 0:
            # better solution: accept directly
            current_state, current_cost = neighbour, neighbour_cost
        else:
            # worse (or equal) solution: accept with probability e^(-delta/T)
            probability = math.exp(-delta / T)
            if random.random() < probability:
                current_state, current_cost = neighbour, neighbour_cost

        iteration += 1
        if iteration % 20 == 0:
            print(f"  iter {iteration:4d}   T = {T:9.4f}   cost = {current_cost}")

        T = alpha * T                                            # cooling

    return current_state, current_cost, iteration


def show(state):
    n = len(state)
    for r in range(n):
        print(" ".join("Q" if state[c] == r else "." for c in range(n)))


if __name__ == "__main__":
    N = 4                    # number of queens (try 8 with alpha = 0.995 and T = 10)
    for attempt in range(1, 11):          # restart if the run ends without a solution
        print(f"\n--- Attempt {attempt} ---")
        state, cost, iters = simulated_annealing(N, T=1000, alpha=0.95)
        if cost == 0:
            print(f"\nGoal state found after {iters} iterations")
            print("State:", state)
            show(state)
            break
        print("Solution not found, final cost =", cost)
