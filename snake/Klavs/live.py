import sys
import tkinter as tk
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from snake_env import SnakeEnv
from agent import act


class SnakeLive:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Klavs Q-learning čūska")
        self.env = SnakeEnv("karte_1", 42)
        self.view = self.env.reset()
        self.canvas = tk.Canvas(self.root, width=600, height=600, bg="#172238")
        self.canvas.pack(padx=12, pady=12)
        self.status = tk.Label(self.root, text="", font=("Arial", 12))
        self.status.pack(pady=(0, 12))
        self.game = 1
        self.scores = []
        self.root.after(120, self.update)

    def draw(self):
        self.canvas.delete("all")
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        cell_width = width / self.env.width
        cell_height = height / self.env.height

        for row, column in self.env.walls:
            self.canvas.create_rectangle(
                column * cell_width, row * cell_height,
                (column + 1) * cell_width, (row + 1) * cell_height,
                fill="#62748a", outline="#62748a",
            )
        if self.view.food:
            row, column = self.view.food
            self.canvas.create_oval(
                column * cell_width + 5, row * cell_height + 5,
                (column + 1) * cell_width - 5, (row + 1) * cell_height - 5,
                fill="#ff6868",
            )
        for row, column in reversed(self.view.snake):
            self.canvas.create_rectangle(
                column * cell_width + 2, row * cell_height + 2,
                (column + 1) * cell_width - 2, (row + 1) * cell_height - 2,
                fill="#55c9a5",
            )

    def update(self):
        if self.env.done:
            self.scores.append(self.env.score)
            best = max(self.scores)
            self.status.configure(
                text=f"Spēle {self.game} | āboli {self.env.score} | labākais {best}"
            )
            self.env = SnakeEnv("karte_1", 42 + self.game)
            self.view = self.env.reset()
            self.game += 1
        else:
            action = act(self.view)
            self.view, _, done = self.env.step(action)
            self.status.configure(
                text=f"Spēle {self.game} | āboli {self.env.score}"
            )
        self.draw()
        self.root.after(120, self.update)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    SnakeLive().run()
