# Sudoku CSP Solver
# Uses: Backtracking + Forward Checking + AC-3

from collections import deque
import os
print(os.getcwd())
# Read board from file
def read_board(filename):
    board = []
    with open(filename, 'r') as f:
        for line in f:
            board.append([int(x) for x in line.strip()])
    return board


# Print board
def print_board(board):
    for row in board:
        print(" ".join(str(x) for x in row))


# Get all neighbors of a cell (row, col)
def get_neighbors(row, col):
    neighbors = set()

    # Row & Column
    for i in range(9):
        neighbors.add((row, i))
        neighbors.add((i, col))

    # 3x3 box
    start_row = (row // 3) * 3
    start_col = (col // 3) * 3

    for i in range(3):
        for j in range(3):
            neighbors.add((start_row + i, start_col + j))

    neighbors.remove((row, col))
    return neighbors


# Initialize domains
def initialize_domains(board):
    domains = {}

    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                domains[(r, c)] = set(range(1, 10))
            else:
                domains[(r, c)] = {board[r][c]}

    return domains


# AC-3 Algorithm
def AC3(domains):
    queue = deque()

    # Add all arcs
    for cell in domains:
        for neighbor in get_neighbors(*cell):
            queue.append((cell, neighbor))

    while queue:
        xi, xj = queue.popleft()

        if revise(domains, xi, xj):
            if len(domains[xi]) == 0:
                return False

            for neighbor in get_neighbors(*xi):
                if neighbor != xj:
                    queue.append((neighbor, xi))

    return True


# Revise function
def revise(domains, xi, xj):
    revised = False

    for x in set(domains[xi]):
        if all(x == y for y in domains[xj]):
            domains[xi].remove(x)
            revised = True

    return revised


# Check consistency
def is_consistent(board, row, col, num):
    # Row
    for i in range(9):
        if board[row][i] == num:
            return False

    # Column
    for i in range(9):
        if board[i][col] == num:
            return False

    # Box
    start_row = (row // 3) * 3
    start_col = (col // 3) * 3

    for i in range(3):
        for j in range(3):
            if board[start_row + i][start_col + j] == num:
                return False

    return True


# Forward Checking + Backtracking
def backtrack(board, domains):
    # Find unassigned cell
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:

                for num in sorted(domains[(r, c)]):  # numerical order
                    if is_consistent(board, r, c, num):

                        # Assign
                        board[r][c] = num
                        saved_domains = {k: set(v) for k, v in domains.items()}
                        domains[(r, c)] = {num}

                        # Forward checking
                        for neighbor in get_neighbors(r, c):
                            if num in domains[neighbor]:
                                domains[neighbor].discard(num)

                        # AC-3 propagation
                        if AC3(domains):
                            result = backtrack(board, domains)
                            if result:
                                return True

                        # Backtrack
                        board[r][c] = 0
                        domains = saved_domains

                return False

    return True


# Main
if __name__ == "__main__":
    board = read_board("easy.txt")

    print("Input Sudoku:")
    print_board(board)

    domains = initialize_domains(board)

    # Initial AC-3
    AC3(domains)

    if backtrack(board, domains):
        print("\nSolved Sudoku:")
        print_board(board)
    else:
        print("No solution found.")