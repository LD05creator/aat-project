import ctypes
import tkinter as tk
from tkinter import messagebox

SIZE = 4

# ---------------- LOAD C ENGINE ----------------

# Windows
lib = ctypes.CDLL("./game2048.dll")

# Define return types
lib.get_board.restype = ctypes.POINTER(ctypes.c_int)
lib.get_score.restype = ctypes.c_int
lib.get_high_score.restype = ctypes.c_int
lib.is_game_won.restype = ctypes.c_int
lib.is_game_over.restype = ctypes.c_int

# Initialize game (C code runs here)
lib.init_game()

# ---------------- GUI SETUP ----------------

root = tk.Tk()
root.title("2048 Game (C Engine + Python GUI)")
root.resizable(False, False)
root.configure(bg="#faf8ef")

game_active = True

# ---------------- SCORE DISPLAY ----------------

top_frame = tk.Frame(root, bg="#faf8ef")
top_frame.pack(pady=10)

score_label = tk.Label(
    top_frame,
    font=("Arial", 14, "bold"),
    bg="#faf8ef"
)
score_label.pack(side=tk.LEFT, padx=20)

high_score_label = tk.Label(
    top_frame,
    font=("Arial", 14, "bold"),
    bg="#faf8ef"
)
high_score_label.pack(side=tk.LEFT, padx=20)

# ---------------- GAME GRID ----------------

grid_frame = tk.Frame(root, bg="#bbada0", padx=10, pady=10)
grid_frame.pack()

tiles = [[None for _ in range(SIZE)] for _ in range(SIZE)]

for i in range(SIZE):
    for j in range(SIZE):
        lbl = tk.Label(
            grid_frame,
            width=4,
            height=2,
            font=("Arial", 24, "bold"),
            bg="#cdc1b4",
            fg="#776e65"
        )
        lbl.grid(row=i, column=j, padx=5, pady=5)
        tiles[i][j] = lbl

# ---------------- TILE COLORS ----------------

def get_tile_color(value):
    colors = {
        0: "#cdc1b4",
        2: "#eee4da",
        4: "#ede0c8",
        8: "#f2b179",
        16: "#f59563",
        32: "#f67c5f",
        64: "#f65e3b",
        128: "#edcf72",
        256: "#edcc61",
        512: "#edc850",
        1024: "#edc53f",
        2048: "#edc22e"
    }
    return colors.get(value, "#3c3a32")

# ---------------- UPDATE GUI FROM C ----------------

def update_ui():
    board_ptr = lib.get_board()
    board = [board_ptr[i] for i in range(16)]

    score_label.config(text=f"Score: {lib.get_score()}")
    high_score_label.config(text=f"High Score: {lib.get_high_score()}")

    for i in range(SIZE):
        for j in range(SIZE):
            val = board[i * SIZE + j]
            tiles[i][j].config(
                text="" if val == 0 else str(val),
                bg=get_tile_color(val)
            )

# ---------------- KEY HANDLING ----------------

def handle_key(event):
    global game_active

    if not game_active:
        return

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

    if lib.is_game_won():
        game_active = False
        messagebox.showinfo("You Win!", "🎉 Congratulations! You reached 2048!")

    elif lib.is_game_over():
        game_active = False
        messagebox.showerror("Game Over", "❌ No more moves available.")

# ---------------- NEW GAME ----------------

def new_game():
    global game_active
    game_active = True
    lib.init_game()
    update_ui()

new_game_btn = tk.Button(
    root,
    text="New Game",
    font=("Arial", 12),
    command=new_game
)
new_game_btn.pack(pady=10)

# ---------------- START APP ----------------

root.bind("<Key>", handle_key)
update_ui()
root.mainloop()
