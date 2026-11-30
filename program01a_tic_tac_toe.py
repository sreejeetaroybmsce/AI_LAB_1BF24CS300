# Tic-Tac-Toe: Minimax computer (X) versus a random player (O)
import random

WIN_LINES = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]

def show(b):
    for r in range(3):
        print(" " + " | ".join(b[3*r:3*r+3]))
        if r < 2:
            print("---+---+---")
    print()

def winner(b):
    for a, c, d in WIN_LINES:
        if b[a] != " " and b[a] == b[c] == b[d]:
            return b[a]
    return None

def free_cells(b):
    return [i for i, v in enumerate(b) if v == " "]

def minimax(b, player):
    """Returns +1 if X wins, -1 if O wins, 0 for a draw (X maximises)."""
    w = winner(b)
    if w == "X": return 1
    if w == "O": return -1
    if not free_cells(b): return 0
    scores = []
    for m in free_cells(b):
        b[m] = player
        scores.append(minimax(b, "O" if player == "X" else "X"))
        b[m] = " "
    return max(scores) if player == "X" else min(scores)

def best_move(b, player):
    best, move = None, None
    for m in free_cells(b):
        b[m] = player
        s = minimax(b, "O" if player == "X" else "X")
        b[m] = " "
        better = best is None or (s > best if player == "X" else s < best)
        if better:
            best, move = s, m
    return move

def play(seed):
    random.seed(seed)
    board = [" "] * 9
    turn = "X"
    while True:
        if turn == "X":
            m = best_move(board, "X")
        else:
            m = random.choice(free_cells(board))
        board[m] = turn
        print(f"Player {turn} plays cell {m + 1}")
        show(board)
        w = winner(board)
        if w:
            print(f"Result: {w} wins!")
            return
        if not free_cells(board):
            print("Result: Draw")
            return
        turn = "O" if turn == "X" else "X"

if __name__ == "__main__":
    print("Cells are numbered 1-9 from top-left to bottom-right.\n")
    play(seed=5)
