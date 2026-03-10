"""
Tic Tac Toe Player
"""

import math
import copy

X = "X"
O = "O"
EMPTY = None


def initial_state():
    """
    Returns starting state of the board.
    """
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]


def player(board):
    """
    Returns player who has the next turn on a board.
    """
    x_count = 0
    o_count = 0

    for row in board:
        for cell in row:
            if cell == X:                          # Count the number of X's
                x_count += 1
            elif cell == O:                        # Count the number of O's
                o_count += 1
    
    #X starts, and players alternate turns.
    if x_count == o_count:
        return X
    else:
        return O


def actions(board):
    """
    Returns set of all possible actions (i, j) available on the board.
    """
    possible_actions = set()

    for i in range(3):                           #the board is a 3x3 list of lists.
        for j in range(3):
            if board[i][j] == EMPTY:             #if a cell is EMPTY, then the action (i, j) is a valid move.
                possible_actions.add((i, j))
    return possible_actions
        


def result(board, action):
    """
    Returns the board that results from making move (i, j) on the board.
    """
    i, j = action

    # Check if the action is valid
    if board[i][j] is not EMPTY:
        raise Exception("Invalid action")
    
    # Create a deep copy of the board.
    new_board = copy.deepcopy(board)

    # Update the current player's move on the new board.
    new_board[i][j] = player(board)

    return new_board


def winner(board):
    """
    Returns the winner of the game, if there is one.
    """
    # Check rows for winner
    for row in board:
        if row[0] == row[1] == row[2] and row[0] is not EMPTY:         #If every cell in a row is the same (and not EMPTY), then that player has won.
            return row[0]
        
    # Check columns for winner
    for j in range(3):
        if board[0][j] == board[1][j] == board[2][j] and board[0][j] is not EMPTY:   #If every cell in a column is the same (and not EMPTY), then that player has won.
            return board[0][j]
        
    # Check principal diagonal for winner
    if board[0][0] == board[1][1] == board[2][2] and board[0][0] is not EMPTY:       #If every cell in the main diagonal is the same (and not EMPTY), then that player has won.
        return board[0][0]
    
    # Check secondary diagonal for winner
    if board[0][2] == board[1][1] == board[2][0] and board[0][2] is not EMPTY:        #If every cell in the anti-diagonal is the same (and not EMPTY), then that player has won.
        return board[0][2]
    
    # If no winner, return None
    return None


def terminal(board):
    """
    Returns True if game is over, False otherwise.
    """
    #If someone has won the game.
    if winner(board) is not None:
        return True
    
    #If there are still empty cells left on the board, then the game is not over.
    for row in board:
        if EMPTY in row:
            return False
        
    #If there are no empty cells left on the board and no winner -> tie.
    return True


def utility(board):
    """
    Returns 1 if X has won the game, -1 if O has won, 0 otherwise.
    """
    result = winner(board)


    #Recolect the points of the game.
    if result == X:
        return 1
    elif result == O:
        return -1
    else:
        return 0
    
#functions: max_value and min_value return values e.g. {1, 0, -1}.

def max_value(board):
    if terminal(board):
        return utility(board)
    
    v = -math.inf                            #v = -infinity.

    for action in actions(board):
        v = max(v, min_value(result(board, action)))
    
    return v

def min_value(board):
    if terminal(board):
        return utility(board)
    
    v = math.inf                             #v = infinity.

    for action in actions(board):
        v = min(v, max_value(result(board, action)))
    
    return v



def minimax(board):
    """
    Returns the optimal action for the current player on the board.
    """
    if terminal(board):
        return None
    
    turn = player(board)

    #If it's X's turn, we want to maximize the score.
    if turn == X:
        best_action = None
        best_score = -math.inf

        for action in actions(board):
            score = min_value(result(board, action))

            if score > best_score:
                best_score = score
                best_action = action
        
        return best_action
    
    #If it's O's turn, we want to minimize the score.
    else:
        best_action = None
        best_score = math.inf

        for action in actions(board):
            score = max_value(result(board, action))

            if score < best_score:
                best_score = score
                best_action = action

        return best_action
