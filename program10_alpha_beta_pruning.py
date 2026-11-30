# Minimax with Alpha-Beta pruning on an explicit game tree
import math

# Leaves are numbers, internal nodes are lists. Depth 3: MAX -> MIN -> MAX -> leaves
tree = [
    [[3, 5], [6, 9]],
    [[1, 2], [0, -1]],
    [[7, 4], [8, 6]],
]

pruned = []
visited = []

def alphabeta(node, depth, alpha, beta, is_max, label="root"):
    pad = "  " * depth
    if not isinstance(node, list):
        visited.append(node)
        print(f"{pad}leaf {label} = {node}")
        return node
    print(f"{pad}{'MAX' if is_max else 'MIN'} node {label}  (alpha={alpha}, beta={beta})")
    if is_max:
        value = -math.inf
        for i, child in enumerate(node):
            value = max(value, alphabeta(child, depth + 1, alpha, beta, False, f"{label}.{i}"))
            alpha = max(alpha, value)
            if alpha >= beta:
                for k in range(i + 1, len(node)):
                    pruned.append(f"{label}.{k}")
                    print(f"{pad}  PRUNE {label}.{k}  (alpha={alpha} >= beta={beta})")
                break
        print(f"{pad}{label} returns {value}")
        return value
    value = math.inf
    for i, child in enumerate(node):
        value = min(value, alphabeta(child, depth + 1, alpha, beta, True, f"{label}.{i}"))
        beta = min(beta, value)
        if alpha >= beta:
            for k in range(i + 1, len(node)):
                pruned.append(f"{label}.{k}")
                print(f"{pad}  PRUNE {label}.{k}  (alpha={alpha} >= beta={beta})")
            break
    print(f"{pad}{label} returns {value}")
    return value

def count_leaves(n):
    return 1 if not isinstance(n, list) else sum(count_leaves(c) for c in n)

if __name__ == "__main__":
    print("Game tree:", tree, "\n")
    best = alphabeta(tree, 0, -math.inf, math.inf, True)
    print("\nValue of the root (MAX) =", best)
    print("Leaves evaluated        :", len(visited), "of", count_leaves(tree), visited)
    print("Pruned sub-trees        :", pruned)
