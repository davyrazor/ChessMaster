import tkinter as tk
import main

# Window
root = tk.Tk()
root.title("ChessMaster")
root.geometry("640x820")
root.resizable(False, False)

# Heading
title = tk.Label(
    root,
    text="♔ ChessMaster ♚",
    font=("Arial", 26, "bold")
)
title.pack(pady=15)

# Turn indicator
turn_label = tk.Label(
    root,
    text="White's turn",
    font=("Arial", 15)
)
turn_label.pack(pady=5)

# Chessboard container
board_frame = tk.Frame(root, width=460, height=460)
board_frame.pack(pady=10)

board_frame.grid_propagate(False)
selected_square = None
buttons = []
game_over = False
legal_squares = set()
move_history = []

def promote_pawn_gui(row, column):

    piece = main.board[row][column]

    if piece == "♙" and row == 0:
        choices = {
            "Queen": "♕",
            "Rook": "♖",
            "Bishop": "♗",
            "Knight": "♘"
        }

    elif piece == "♟" and row == 7:
        choices = {
            "Queen": "♛",
            "Rook": "♜",
            "Bishop": "♝",
            "Knight": "♞"
        }

    else:
        return

    popup = tk.Toplevel(root)
    popup.title("Pawn Promotion")
    popup.resizable(False, False)
    popup.transient(root)
    popup.grab_set()

    tk.Label(
        popup,
        text="Choose your promotion:",
        font=("Arial", 15, "bold")
    ).pack(padx=25, pady=15)

    def choose_promotion(new_piece):
        main.board[row][column] = new_piece
        draw_board()
        popup.destroy()

    for name, symbol in choices.items():
        tk.Button(
            popup,
            text=f"{symbol}  {name}",
            font=("DejaVu Sans", 18),
            width=14,
            command=lambda p=symbol: choose_promotion(p)
        ).pack(padx=20, pady=4)

    popup.protocol("WM_DELETE_WINDOW", lambda: None)

    root.wait_window(popup)


def update_game_status():

    current_player = main.turn

    in_check = main.is_in_check(
        main.board,
        current_player
    )

    has_moves = main.has_legal_move(
        main.board,
        current_player,main.last_move
    
    )

    # CHECKMATE
    if in_check and not has_moves:

        winner = "Black" if current_player == "white" else "White"

        turn_label.config(text="Game Over")

        status_label.config(
            text=f"Checkmate! {winner} wins!"
        )

        return True

    # STALEMATE
    if not in_check and not has_moves:

        turn_label.config(text="Game Over")

        status_label.config(
            text="Stalemate! The game is a draw."
        )

        return True

    # CHECK
    if in_check:

        status_label.config(
            text=f"{current_player.capitalize()} is in CHECK!"
        )

    else:

        status_label.config(
            text="Select a piece"
        )

    return False


def calculate_legal_squares(from_row, from_column):
    piece = main.board[from_row][from_column]

    own_pieces = (
        main.white_pieces
        if main.turn == "white"
        else main.black_pieces
    )

    possible_moves = set()

    for to_row in range(8):
        for to_column in range(8):

            target = main.board[to_row][to_column]

            # Cannot move onto our own piece or capture a king
            if target in own_pieces or target in ("♔", "♚"):
                continue

            # Castling will be highlighted separately later
            if piece in ("♔", "♚") and abs(to_column - from_column) == 2:
                continue

            # Exclude en passant from ordinary move highlighting
            if (
                piece in ("♙", "♟")
                and from_column != to_column
                and target == "·"
            ):
                continue

            valid = main.is_valid_move(
                main.board,
                piece,
                from_row,
                from_column,
                to_row,
                to_column,
                main.turn,
                main.last_move,
                True,
                True
            )

            if not valid:
                continue

            # Temporarily make the move
            main.board[from_row][from_column] = "·"
            main.board[to_row][to_column] = piece

            king_safe = not main.is_in_check(
                main.board,
                main.turn
            )

            # Restore the original position
            main.board[from_row][from_column] = piece
            main.board[to_row][to_column] = target

            if king_safe:
                possible_moves.add((to_row, to_column))

    return possible_moves

def square_name(row, column):
    return f"{chr(column + 97)}{8 - row}"


def refresh_move_history():
    history_text.config(state="normal")
    history_text.delete("1.0", tk.END)

    for index in range(0, len(move_history), 2):

        white_move = move_history[index][1]

        black_move = ""

        if index + 1 < len(move_history):
            black_move = move_history[index + 1][1]

        move_number = index // 2 + 1

        history_text.insert(
            tk.END,
            f"{move_number}. {white_move:<25} {black_move}\n"
        )

    history_text.config(state="disabled")
    history_text.see(tk.END)


def record_move(
    moving_piece,
    from_row,
    from_column,
    to_row,
    to_column,
    captured_piece="·",
    special=None
):

    start = square_name(from_row, from_column)
    destination = square_name(to_row, to_column)

    if special == "kingside":
        notation = "O-O"

    elif special == "queenside":
        notation = "O-O-O"

    else:
        separator = "×" if captured_piece != "·" or special == "en_passant" else "→"

        notation = f"{moving_piece} {start} {separator} {destination}"

        if special == "en_passant":
            notation += " e.p."

        promoted_piece = main.board[to_row][to_column]

        if (
            moving_piece in ("♙", "♟")
            and promoted_piece not in ("♙", "♟")
        ):
            notation += f" = {promoted_piece}"

    move_history.append((main.turn, notation))

    refresh_move_history()

def square_clicked(row, column):
    global selected_square, game_over, legal_squares
    if game_over:
        return

    piece = main.board[row][column]

    # FIRST CLICK: Select a piece
    if selected_square is None:

        if piece == "·":
            status_label.config(text="Select a piece first.")
            return
        own_pieces = (
            main.white_pieces
            if main.turn == "white"
            else main.black_pieces
        )

        if piece not in own_pieces:
            status_label.config(text=f"It's {main.turn}'s turn!")
            return

        selected_square = (row, column)
        legal_squares = calculate_legal_squares(row, column)

        status_label.config(
            text=f"Selected {piece} on {chr(column + 97)}{8 - row}"
        )

        draw_board()
        return

    # SECOND CLICK: Choose destination
    from_row, from_column = selected_square
    to_row, to_column = row, column

    moving_piece = main.board[from_row][from_column]
    captured_piece = main.board[to_row][to_column]

    selected_square = None
    legal_squares.clear()


    # Clicking the same square cancels selection
    if (from_row, from_column) == (to_row, to_column):
        status_label.config(text="Selection cancelled.")
        draw_board()
        return

    # Don't capture your own pieces or either king
    own_pieces = (
        main.white_pieces
        if main.turn == "white"
        else main.black_pieces
    )

    if captured_piece in own_pieces or captured_piece in ("♔", "♚"):
        status_label.config(text="Invalid destination.")
        draw_board()
        return

        # CASTLING
    if moving_piece in ("♔", "♚") and abs(to_column - from_column) == 2:

        if main.turn == "white":
            king_moved = main.white_king_moved

            if to_column > from_column:
                rook_moved = main.white_kingside_rook_moved
            else:
                rook_moved = main.white_queenside_rook_moved

        else:
            king_moved = main.black_king_moved

            if to_column > from_column:
                rook_moved = main.black_kingside_rook_moved
            else:
                rook_moved = main.black_queenside_rook_moved

        valid = main.is_valid_castling(
            main.board,
            from_row,
            from_column,
            to_row,
            to_column,
            main.turn,
            king_moved,
            rook_moved
        )

        if not valid:
            status_label.config(text="Castling is not allowed here.")
            draw_board()
            return

        # Save the original board in case we need to undo
        original_board = [r.copy() for r in main.board]

        # Move both king and rook
        main.perform_castling(
            main.board,
            from_row,
            from_column,
            to_row,
            to_column
        )

        # Make sure the king remains safe
        if main.is_in_check(main.board, main.turn):
            for r in range(8):
                main.board[r][:] = original_board[r]

            status_label.config(text="Castling would leave your king in check.")
            draw_board()
            return

        # Update movement history
        if main.turn == "white":
            main.white_king_moved = True

            if to_column > from_column:
                main.white_kingside_rook_moved = True
            else:
                main.white_queenside_rook_moved = True

        else:
            main.black_king_moved = True

            if to_column > from_column:
                main.black_kingside_rook_moved = True
            else:
                main.black_queenside_rook_moved = True

        main.last_move = {
            "piece": moving_piece,
            "from_row": from_row,
            "from_column": from_column,
            "to_row": to_row,
            "to_column": to_column
        }

        record_move(
            moving_piece,
            from_row,
            from_column,
            to_row,
            to_column,
            special="kingside" if to_column > from_column else "queenside"
        )

        


        # Switch turns
        main.turn = "black" if main.turn == "white" else "white"

        turn_label.config(text=f"{main.turn.capitalize()}'s turn")
        

        draw_board()

        game_over = update_game_status()
        return

        # EN PASSANT
    if main.is_valid_en_passant(
        main.board,
        from_row,
        from_column,
        to_row,
        to_column,
        main.turn,
        main.last_move
    ):

        # Save the original board before moving
        original_board = [r.copy() for r in main.board]

        # Remember the captured pawn
        captured_pawn = main.board[from_row][to_column]

        # Perform the special capture
        main.perform_en_passant(
            main.board,
            from_row,
            from_column,
            to_row,
            to_column
        )

        # Check whether our king is still safe
        if main.is_in_check(main.board, main.turn):

            for r in range(8):
                main.board[r][:] = original_board[r]

            status_label.config(
                text="En passant would leave your king in check."
            )

            draw_board()
            
            return

        # Save move history
        main.last_move = {
            "piece": moving_piece,
            "from_row": from_row,
            "from_column": from_column,
            "to_row": to_row,
            "to_column": to_column
        }

        record_move(
            moving_piece,
            from_row,
            from_column,
            to_row,
            to_column,
            captured_pawn,
            special="en_passant"
        )

        # Switch turns
        main.turn = "black" if main.turn == "white" else "white"

        turn_label.config(
            text=f"{main.turn.capitalize()}'s turn"
        )

        status_label.config(
            text=f"En passant! Captured {captured_pawn}"
        )

        draw_board()
        game_over = update_game_status()
        return

    # Check whether the piece can move there
    valid = main.is_valid_move(
        main.board,
        moving_piece,
        from_row,
        from_column,
        to_row,
        to_column,
        main.turn,
        main.last_move,
        True,
        True
    )

    if not valid:
        status_label.config(text="Invalid move for that piece.")
        draw_board()
        return

    # Temporarily make the move
    main.move_piece(
        main.board,
        from_row,
        from_column,
        to_row,
        to_column
    )

    # Reject moves that leave our king in check
    if main.is_in_check(main.board, main.turn):
        main.board[from_row][from_column] = moving_piece
        main.board[to_row][to_column] = captured_piece

        status_label.config(text="Your king would be in check!")
        draw_board()
        return

    # Remember the move for en passant
    main.last_move = {
        "piece": moving_piece,
        "from_row": from_row,
        "from_column": from_column,
        "to_row": to_row,
        "to_column": to_column
    }

    promote_pawn_gui(to_row, to_column)
    record_move(
    moving_piece,
    from_row,
    from_column,
    to_row,
    to_column,
    captured_piece
)

    

    # Remember king and rook movement
    if moving_piece == "♔":
        main.white_king_moved = True
    elif moving_piece == "♚":
        main.black_king_moved = True
    elif moving_piece == "♖":
        if (from_row, from_column) == (7, 0):
            main.white_queenside_rook_moved = True
        elif (from_row, from_column) == (7, 7):
            main.white_kingside_rook_moved = True
    elif moving_piece == "♜":
        if (from_row, from_column) == (0, 0):
            main.black_queenside_rook_moved = True
        elif (from_row, from_column) == (0, 7):
            main.black_kingside_rook_moved = True

        # Switch turns
    main.turn = "black" if main.turn == "white" else "white"

    turn_label.config(text=f"{main.turn.capitalize()}'s turn")

    draw_board()

    # Detect check, checkmate or stalemate
    game_over = update_game_status()


def new_game():
    global selected_square, game_over, legal_squares

    # Restore the starting board
    main.board = [
        ["♜", "♞", "♝", "♛", "♚", "♝", "♞", "♜"],
        ["♟", "♟", "♟", "♟", "♟", "♟", "♟", "♟"],
        ["·", "·", "·", "·", "·", "·", "·", "·"],
        ["·", "·", "·", "·", "·", "·", "·", "·"],
        ["·", "·", "·", "·", "·", "·", "·", "·"],
        ["·", "·", "·", "·", "·", "·", "·", "·"],
        ["♙", "♙", "♙", "♙", "♙", "♙", "♙", "♙"],
        ["♖", "♘", "♗", "♕", "♔", "♗", "♘", "♖"]
    ]

    # Reset game state
    main.turn = "white"
    main.last_move = None
    main.game_running = True

    # Restore castling rights
    main.white_king_moved = False
    main.black_king_moved = False

    main.white_kingside_rook_moved = False
    main.white_queenside_rook_moved = False
    main.black_kingside_rook_moved = False
    main.black_queenside_rook_moved = False

    # Reset GUI state
    selected_square = None
    game_over = False
    legal_squares.clear()
    move_history.clear()
    refresh_move_history()

    turn_label.config(text="White's turn")
    status_label.config(text="New game started!")

    draw_board()




def draw_board():

    # Find the king currently in check
    checked_king_square = None

    if main.is_in_check(main.board, main.turn):

        king_piece = "♔" if main.turn == "white" else "♚"

        for r in range(8):
            for c in range(8):

                if main.board[r][c] == king_piece:
                    checked_king_square = (r, c)
                    break

            if checked_king_square is not None:
                break

    # Draw the board
    for row in range(8):
        for column in range(8):

            piece = main.board[row][column]

            # Normal chessboard colours
            if (row + column) % 2 == 0:
                colour = "#EEEED2"
            else:
                colour = "#769656"

            # Highlight legal destinations
            if (row, column) in legal_squares:
                colour = "#BACA44"

            # Highlight selected piece
            if selected_square == (row, column):
                colour = "#F6F669"

            # Highlight king in check (highest priority)
            if checked_king_square == (row, column):
                colour = "#E57373"

            buttons[row][column].config(
                text="" if piece == "·" else piece,
                bg=colour
            )



# Give all chessboard rows and columns equal space
for i in range(8):
    board_frame.grid_rowconfigure(i, weight=1, uniform="board")
    board_frame.grid_columnconfigure(i, weight=1, uniform="board")
# Create the 64 squares
for row in range(8):
    button_row = []

    for column in range(8):
        button = tk.Button(
            board_frame,
            font=("DejaVu Sans", 25),
            width=2,
            height=1,
            relief="flat",
            command=lambda r=row, c=column: square_clicked(r, c)
        )

        button.grid(row=row, column=column, sticky="nsew")
        button_row.append(button)

    buttons.append(button_row)

# Move History panel
history_frame = tk.LabelFrame(
    root,
    text="Move History",
    font=("Arial", 12, "bold")
)

history_frame.pack(padx=15, pady=5)

history_text = tk.Text(
    history_frame,
    height=4,
    width=48,
    font=("Consolas", 10),
    state="disabled",
    wrap="none"
)

history_text.pack(padx=5, pady=5)
# Status message
status_label = tk.Label(
    root,
    text="Select a chess piece",
    font=("Arial", 13)
)
status_label.pack(pady=10)

# New Game button
new_game_button = tk.Button(
    root,
    text="⟳ New Game",
    font=("Arial", 13, "bold"),
    command=new_game,
    bg="#769656",
    fg="white",
    padx=15,
    pady=5
)

new_game_button.pack(pady=10)

draw_board()

root.mainloop()