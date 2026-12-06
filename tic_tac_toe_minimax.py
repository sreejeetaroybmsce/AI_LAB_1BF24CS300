# Tic-Tac-Toe: Human (X) versus Computer (O) using the Minimax algorithm
# Scores are from the computer's point of view: +1 computer wins, -1 human wins, 0 draw

board = [" "] * 9

WIN_LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8),      # rows
             (0, 3, 6), (1, 4, 7), (2, 5, 8),      # columns
             (0, 4, 8), (2, 4, 6)]                 # diagonals


def display():
    for r in range(3):
        print(" " + " | ".join(board[3 * r:3 * r + 3]))
        if r < 2:
            print("---+---+---")
    print()


def check_winner(player):
    for a, b, c in WIN_LINES:
        if board[a] == board[b] == board[c] == player:
            return True
    return False


def is_full():
    return " " not in board


def minimax(is_maximizing):
    # Terminal conditions
    if check_winner("O"):
        return 1
    if check_winner("X"):
        return -1
    if is_full():
        return 0

    if is_maximizing:                       # computer's turn: maximum score
        best_score = -float("inf")
        for i in range(9):
            if board[i] == " ":
                board[i] = "O"              # try a move
                score = minimax(False)      # human plays next
                board[i] = " "              # undo the try
                best_score = max(best_score, score)
        return best_score
    else:                                   # human's turn: minimum score
        best_score = float("inf")
        for i in range(9):
            if board[i] == " ":
                board[i] = "X"              # try a move
                score = minimax(True)       # computer plays next
                board[i] = " "              # undo the try
                best_score = min(best_score, score)
        return best_score


def computer_move():
    best_score = -float("inf")
    best_move = -1
    for i in range(9):
        if board[i] == " ":
            board[i] = "O"                  # temporary move
            score = minimax(False)
            board[i] = " "                  # restore board
            if score > best_score:
                best_score = score
                best_move = i
    board[best_move] = "O"                  # permanent move
    print(f"Computer plays position {best_move}")


def play_game():
    print("You are X, computer is O. Positions are 0-8:")
    print(" 0 | 1 | 2\n---+---+---\n 3 | 4 | 5\n---+---+---\n 6 | 7 | 8\n")
    while True:
        display()
        try:
            move = int(input("Enter position (0-8): "))
        except ValueError:
            print("Invalid move")
            continue
        if move < 0 or move > 8 or board[move] != " ":
            print("Invalid move")
            continue
        board[move] = "X"
        if check_winner("X"):
            display()
            print("Human Wins")
            break
        if is_full():
            display()
            print("Draw")
            break
        computer_move()
        if check_winner("O"):
            display()
            print("Computer Wins")
            break
        if is_full():
            display()
            print("Draw")
            break


if __name__ == "__main__":
    play_game()
