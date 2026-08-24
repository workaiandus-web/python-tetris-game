import tkinter as tk
from tkinter import messagebox
import random
import time

# --- Game Configuration Constants (3% ga kichiklashtirilgan) ---
GRID_SIZE = 78       # 80 * 0.97 ≈ 78
FIELD_WIDTH = 10
FIELD_HEIGHT = 20

SCREEN_WIDTH = 834   # 860 * 0.97 ≈ 834
SCREEN_HEIGHT = 1843 # 1900 * 0.97 ≈ 1843

COLORS = [
    '#000000', # Empty space
    '#FF3333', # Z-shape
    '#33FF33', # S-shape
    '#3333FF', # J-shape
    '#FFFF33', # O-shape
    '#FF33FF', # T-shape
    '#33FFFF', # I-shape
    '#FF9900'  # L-shape
]

SHAPES = [
    [[[1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]]], # Z
    [[[0, 1, 1, 0], [1, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]], # S
    [[[1, 0, 0, 0], [1, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]]], # J
    [[[1, 1, 0, 0], [1, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]], # O
    [[[0, 1, 0, 0], [1, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]]], # T
    [[[1, 1, 1, 1], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]], # I
    [[[0, 0, 1, 0], [1, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]]]  # L
]

def rotate_matrix(matrix):
    return [[matrix[y][x] for y in range(len(matrix))] for x in range(len(matrix[0])-1, -1, -1)]

for i in range(len(SHAPES)):
    base_shape = SHAPES[i][0]
    for _ in range(3):
        base_shape = rotate_matrix(base_shape)
        SHAPES[i].append(base_shape)

class TetrisGame:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Python Tetris")
        self.root.geometry(f"{SCREEN_WIDTH}x{SCREEN_HEIGHT}")
        self.root.resizable(False, False)
        self.root.configure(bg="#1E1E1E")

        # Top Panel: Score and Timer
        self.top_frame = tk.Frame(self.root, bg="#1E1E1E")
        self.top_frame.pack(side=tk.TOP, fill=tk.X, pady=10)

        self.score_label = tk.Label(
            self.top_frame, text="Score: 0", font=("Helvetica", 18, "bold"),
            fg="#FFFFFF", bg="#1E1E1E"
        )
        self.score_label.pack(side=tk.LEFT, padx=30)

        self.time_label = tk.Label(
            self.top_frame, text="Time: 00:00", font=("Helvetica", 18, "bold"),
            fg="#00FFFF", bg="#1E1E1E"
        )
        self.time_label.pack(side=tk.RIGHT, padx=30)

        # Game Board Canvas
        self.canvas = tk.Canvas(
            self.root, width=FIELD_WIDTH * GRID_SIZE, 
            height=FIELD_HEIGHT * GRID_SIZE, bg=COLORS[0],
            highlightthickness=2, highlightbackground="#444444"
        )
        self.canvas.pack(side=tk.TOP, pady=5)

        # Bottom Control Panel (Compact Standard Buttons)
        self.controls_frame = tk.Frame(self.root, bg="#1E1E1E")
        self.controls_frame.pack(side=tk.BOTTOM, pady=10)

        btn_style = {
            "font": ("Helvetica", 11, "bold"), "width": 7, "height": 2,
            "bg": "#333333", "fg": "#FFFFFF", "activebackground": "#555555"
        }

        tk.Button(self.controls_frame, text="▲\nRotate", command=self.action_rotate, **btn_style).grid(row=0, column=1, padx=3, pady=1)
        tk.Button(self.controls_frame, text="◄\nLeft", command=self.action_left, **btn_style).grid(row=1, column=0, padx=3, pady=1)
        tk.Button(self.controls_frame, text="▼\nDrop", command=self.action_down, **btn_style).grid(row=1, column=1, padx=3, pady=1)
        tk.Button(self.controls_frame, text="►\nRight", command=self.action_right, **btn_style).grid(row=1, column=2, padx=3, pady=1)
        
        tk.Button(
            self.controls_frame, text="HARD DROP", command=self.action_hard_drop, 
            font=("Helvetica", 11, "bold"), width=15, height=1, bg="#D9534F", fg="#FFFFFF"
        ).grid(row=2, column=0, columnspan=3, pady=4)

        # Keyboard Event Binding
        self.root.bind("<Key>", self.handle_keyboard)

        self.init_game()
        self.game_loop()
        self.update_timer()
        self.root.mainloop()

    def init_game(self):
        self.field = [[0 for _ in range(FIELD_WIDTH)] for _ in range(FIELD_HEIGHT)]
        self.score = 0
        self.start_time = time.time()
        self.is_game_over = False
        self.fall_speed = 500
        self.score_label.config(text="Score: 0")
        self.time_label.config(text="Time: 00:00")
        self.new_piece()

    def update_timer(self):
        if not self.is_game_over:
            elapsed = int(time.time() - self.start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            self.time_label.config(text=f"Time: {minutes:02d}:{seconds:02d}")
            self.root.after(1000, self.update_timer)

    def new_piece(self):
        self.current_shape_index = random.randint(0, len(SHAPES) - 1)
        self.current_rotation = 0
        self.current_shape = SHAPES[self.current_shape_index][self.current_rotation]
        
        self.current_x = FIELD_WIDTH // 2 - len(self.current_shape[0]) // 2
        self.current_y = 0
        
        if self.check_collision(self.current_x, self.current_y, self.current_shape):
            self.is_game_over = True
            self.draw_field()
            
            elapsed = int(time.time() - self.start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            
            play_again = messagebox.askyesno(
                "Game Over", 
                f"Game Over!\n\nFinal Score: {self.score}\nTime Played: {minutes:02d}:{seconds:02d}\n\nWould you like to play again?"
            )
            if play_again:
                self.init_game()
                self.game_loop()
                self.update_timer()

    def check_collision(self, x, y, shape):
        for row_y, row in enumerate(shape):
            for col_x, cell in enumerate(row):
                if cell == 0: continue
                net_x = x + col_x
                net_y = y + row_y
                if net_x < 0 or net_x >= FIELD_WIDTH or net_y >= FIELD_HEIGHT:
                    return True
                if net_y >= 0 and self.field[net_y][net_x] > 0:
                    return True
        return False

    def freeze_piece(self):
        for row_y, row in enumerate(self.current_shape):
            for col_x, cell in enumerate(row):
                if cell == 1:
                    self.field[self.current_y + row_y][self.current_x + col_x] = self.current_shape_index + 1
        
        self.clear_lines()
        self.new_piece()

    def clear_lines(self):
        lines_to_clear = [y for y in range(FIELD_HEIGHT) if all(self.field[y])]
        
        for y in lines_to_clear:
            del self.field[y]
            self.field.insert(0, [0 for _ in range(FIELD_WIDTH)])
            
        if lines_to_clear:
            points = [0, 100, 300, 700, 1500] 
            self.score += points[len(lines_to_clear)]
            self.score_label.config(text=f"Score: {self.score}")
            if self.fall_speed > 100:
                self.fall_speed -= 10

    def action_left(self):
        if not self.is_game_over and not self.check_collision(self.current_x - 1, self.current_y, self.current_shape):
            self.current_x -= 1
            self.draw_field()

    def action_right(self):
        if not self.is_game_over and not self.check_collision(self.current_x + 1, self.current_y, self.current_shape):
            self.current_x += 1
            self.draw_field()

    def action_down(self):
        if not self.is_game_over and not self.check_collision(self.current_x, self.current_y + 1, self.current_shape):
            self.current_y += 1
            self.draw_field()

    def action_hard_drop(self):
        if not self.is_game_over:
            while not self.check_collision(self.current_x, self.current_y + 1, self.current_shape):
                self.current_y += 1
            self.freeze_piece()
            self.draw_field()

    def action_rotate(self):
        if not self.is_game_over:
            next_rotation = (self.current_rotation + 1) % 4
            next_shape = SHAPES[self.current_shape_index][next_rotation]
            if not self.check_collision(self.current_x, self.current_y, next_shape):
                self.current_rotation = next_rotation
                self.current_shape = next_shape
                self.draw_field()

    def handle_keyboard(self, event):
        if self.is_game_over:
            return

        if event.keysym == 'Left': self.action_left()
        elif event.keysym == 'Right': self.action_right()
        elif event.keysym == 'Down': self.action_down()
        elif event.keysym == 'Up': self.action_rotate()
        elif event.keysym == 'space': self.action_hard_drop()

    def game_loop(self):
        if not self.is_game_over:
            if not self.check_collision(self.current_x, self.current_y + 1, self.current_shape):
                self.current_y += 1
            else:
                self.freeze_piece()
            self.draw_field()
            self.root.after(self.fall_speed, self.game_loop)

    def draw_field(self):
        self.canvas.delete("all")
        
        for y in range(FIELD_HEIGHT):
            for x in range(FIELD_WIDTH):
                color_index = self.field[y][x]
                if color_index > 0:
                    self.draw_block(x, y, COLORS[color_index])
                    
        if not self.is_game_over:
            for row_y, row in enumerate(self.current_shape):
                for col_x, cell in enumerate(row):
                    if cell == 1:
                        self.draw_block(self.current_x + col_x, self.current_y + row_y, 
                                        COLORS[self.current_shape_index + 1])
        
        for y in range(FIELD_HEIGHT):
            self.canvas.create_line(0, y*GRID_SIZE, FIELD_WIDTH*GRID_SIZE, y*GRID_SIZE, fill="#111111")
        for x in range(FIELD_WIDTH):
            self.canvas.create_line(x*GRID_SIZE, 0, x*GRID_SIZE, FIELD_HEIGHT*GRID_SIZE, fill="#111111")

    def draw_block(self, x, y, color):
        x1, y1 = x * GRID_SIZE, y * GRID_SIZE
        x2, y2 = x1 + GRID_SIZE, y1 + GRID_SIZE
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#000000", width=1)

if __name__ == "__main__":
    TetrisGame()
