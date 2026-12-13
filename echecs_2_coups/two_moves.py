import random
import warnings
import chess
import chess.pgn
from sklearn.ensemble import RandomForestClassifier

random.seed(42)
warnings.filterwarnings("ignore")


def get_board_numbers(board):
    numbers = []
    for square in range(64):
        piece = board.piece_at(square)
        if piece is None:
            numbers.append(0)
        else:
            val = piece.piece_type
            if piece.color == chess.WHITE:
                numbers.append(val)
            else:
                numbers.append(-val)
    if board.turn == chess.WHITE:
        numbers.append(1)
    else:
        numbers.append(0)
    return numbers


games = []
f = open("my_games.pgn")
while True:
    game = chess.pgn.read_game(f)
    if game is None:
        break
    games.append(list(game.mainline_moves()))
f.close()

random.shuffle(games)
cut = int(len(games) * 0.8)
train_games = games[:cut]
test_games = games[cut:]
print("Train games:", len(train_games), "Test games:", len(test_games))


def make_data(games_list):
    X = []
    y_one = []
    y_two = []
    boards = []
    for moves in games_list:
        board = chess.Board()
        for i in range(len(moves) - 1):
            X.append(get_board_numbers(board))
            y_one.append(moves[i].uci())
            y_two.append(moves[i].uci() + " " + moves[i + 1].uci())
            boards.append(board.copy())
            board.push(moves[i])
    return X, y_one, y_two, boards


X_train, y_one_train, y_two_train, _ = make_data(train_games)
X_test, _, y_two_test, test_boards = make_data(test_games)
print("Train positions:", len(X_train), "Test positions:", len(X_test))

model_one = RandomForestClassifier(n_estimators=50, max_depth=15, random_state=42)
model_one.fit(X_train, y_one_train)
print("Model one move: trained")

model_two = RandomForestClassifier(n_estimators=50, max_depth=15, random_state=42)
model_two.fit(X_train, y_two_train)
print("Model two moves: trained")


def predict_one(board):
    pred_uci = model_one.predict([get_board_numbers(board)])[0]
    pred_move = chess.Move.from_uci(pred_uci)
    legal_moves = list(board.legal_moves)
    if pred_move in legal_moves:
        return pred_move
    return random.choice(legal_moves)


def predict_two(board):
    pred = model_two.predict([get_board_numbers(board)])[0]
    move1 = chess.Move.from_uci(pred.split()[0])
    move2 = chess.Move.from_uci(pred.split()[1])
    if move1 not in board.legal_moves:
        move1 = random.choice(list(board.legal_moves))
    next_board = board.copy()
    next_board.push(move1)
    if next_board.is_game_over():
        return move1, None
    if move2 not in next_board.legal_moves:
        move2 = random.choice(list(next_board.legal_moves))
    return move1, move2


good_one_first = 0
good_one_both = 0
good_two_first = 0
good_two_both = 0

for board, real in zip(test_boards, y_two_test):
    real1 = real.split()[0]
    real2 = real.split()[1]

    a1 = predict_one(board)
    board_after = board.copy()
    board_after.push(a1)
    if board_after.is_game_over():
        a2 = None
    else:
        a2 = predict_one(board_after)

    b1, b2 = predict_two(board)

    if a1.uci() == real1:
        good_one_first += 1
        if a2 is not None and a2.uci() == real2:
            good_one_both += 1
    if b1.uci() == real1:
        good_two_first += 1
        if b2 is not None and b2.uci() == real2:
            good_two_both += 1

count = len(test_boards)
print()
print("Results on", count, "test positions")
print("Move by move   -> first move:", round(100 * good_one_first / count, 1), "%  both moves:", round(100 * good_one_both / count, 1), "%")
print("Two at once    -> first move:", round(100 * good_two_first / count, 1), "%  both moves:", round(100 * good_two_both / count, 1), "%")
