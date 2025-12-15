import ctypes
import tkinter as tk

SIZE = 4

# Load C DLL
lib = ctypes.CDLL("./game2048.dll")

lib.get_board.restype = ctypes.POINTER(ctypes.c_int)
lib.get_score.restype = ctypes.c_int
lib.get_high_score.restype = ctypes.c_int

lib.init_game()

# ---------------- GUI ----------------

root = tk.Tk()
root.title("2048 (C Engine + Python GUI)")
root.resizable(False, False)
root.configure(bg="#faf8ef")

# Score display
top = tk.Frame(root, bg="#faf8ef")
top.pack(pady=10)

score_label = tk.Label(top, font=("Arial", 14, "bold"), bg="#faf8ef")
score_label.pack(side=tk.LEFT, padx=20)

high_label = tk.Label(top, font=("Arial", 14, "bold"), bg="#faf8ef")
high_label.pack(side=tk.LEFT, padx=20)

# Grid
grid = tk.Frame(root, bg="#bbada0", padx=10, pady=10)
grid.pack()

tiles = [[None]*SIZE for _ in range(SIZE)]

for i in range(SIZE):
    for j in range(SIZE):
        lbl = tk.Label(
            grid,
            width=4,
            height=2,
            font=("Arial", 24, "bold"),
            bg="#cdc1b4",
            fg="#776e65"
        )
        lbl.grid(row=i, column=j, padx=5, pady=5)
        tiles[i][j] = lbl

# Colors
def tile_color(v):
    colors = {
        0: "#cdc1b4", 2: "#eee4da", 4: "#ede0c8",
        8: "#f2b179", 16: "#f59563", 32: "#f67c5f",
        64: "#f65e3b", 128: "#edcf72", 256: "#edcc61",
        512: "#edc850", 1024: "#edc53f", 2048: "#edc22e"
    }
    return colors.get(v, "#3c3a32")

# Update GUI from C
def update_ui():
    board_ptr = lib.get_board()
    board = [board_ptr[i] for i in range(16)]

    score_label.config(text=f"Score: {lib.get_score()}")
    high_label.config(text=f"High Score: {lib.get_high_score()}")

    for i in range(SIZE):
        for j in range(SIZE):
            val = board[i*SIZE + j]
            tiles[i][j].config(
                text="" if val == 0 else str(val),
                bg=tile_color(val)
            )

# Key handling
def key_handler(event):
    moved = 0
    if event.keysym == "Left":
        moved = lib.move_left()
    elif event.keysym == "Right":
        moved = lib.move_right()
    elif event.keysym == "Up":
        moved = lib.move_up()
    elif event.keysym == "Down":
        moved = lib.move_down()

    if moved:
        update_ui()

# New game
def new_game():
    lib.init_game()
    update_ui()

btn = tk.Button(root, text="New Game", command=new_game)
btn.pack(pady=10)

root.bind("<Key>", key_handler)
update_ui()
root.mainloop()
