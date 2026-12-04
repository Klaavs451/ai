import json
import math
import random
import sys
import tkinter as tk
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from snake_env import ACTIONS, SnakeEnv, is_deadly, next_cell
from train import ALPHA, GAMMA, EPSILON_END, EPSILON_START, features, shaped_reward


MAPS = ("karte_1", "karte_2", "karte_3", "karte_klavs")


class FourSnakeLive:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Četras čūskas — vienlaicīga Q-learning")
        self.speed = tk.IntVar(value=100)
        self.rng = random.Random(42)
        self.q_table = {}
        self.epsilon = EPSILON_START
        self.states = {}
        self.canvases = {}
        self.labels = {}
        self.report_dir = HERE / "report"
        self.report_dir.mkdir(exist_ok=True)

        controls = tk.Frame(self.root)
        controls.pack(fill="x", padx=12, pady=(8, 4))
        tk.Label(controls, text="Ātrums").pack(side="left")
        tk.Scale(
            controls,
            variable=self.speed,
            from_=1,
            to=100,
            orient="horizontal",
            length=400,
        ).pack(side="left")

        grid = tk.Frame(self.root)
        grid.pack(padx=12, pady=8)

        for index, map_name in enumerate(MAPS):
            frame = tk.Frame(grid)
            row, column = divmod(index, 2)
            frame.grid(row=row * 2, column=column, padx=8, pady=8)
            canvas = tk.Canvas(frame, width=360, height=360, bg="#172238")
            canvas.pack()
            label = tk.Label(frame, text="", font=("Arial", 11), justify="left")
            label.pack(anchor="w")
            self.canvases[map_name] = canvas
            self.labels[map_name] = label
            env = SnakeEnv(map_name, 42)
            view = env.reset()
            self.states[map_name] = {
                "env": env,
                "view": view,
                "game": 1,
                "scores": [],
            }

        self.root.after(1, self.update)

    def draw(self, map_name):
        state = self.states[map_name]
        env = state["env"]
        view = state["view"]
        canvas = self.canvases[map_name]
        canvas.delete("all")
        width = int(canvas["width"])
        height = int(canvas["height"])
        cell_width = width / env.width
        cell_height = height / env.height

        for row, column in env.walls:
            canvas.create_rectangle(
                column * cell_width, row * cell_height,
                (column + 1) * cell_width, (row + 1) * cell_height,
                fill="#62748a", outline="#62748a",
            )
        if view.food:
            row, column = view.food
            canvas.create_oval(
                column * cell_width + 4, row * cell_height + 4,
                (column + 1) * cell_width - 4, (row + 1) * cell_height - 4,
                fill="#ff6868",
            )
        for row, column in reversed(view.snake):
            canvas.create_rectangle(
                column * cell_width + 2, row * cell_height + 2,
                (column + 1) * cell_width - 2, (row + 1) * cell_height - 2,
                fill="#55c9a5",
            )

    def update_status(self, map_name):
        state = self.states[map_name]
        scores = state["scores"]
        state["epsilon"] = self.epsilon
        self.labels[map_name].configure(
            text=(
                f"{map_name} | spēle {state['game']} | āboli {state['env'].score}\n"
                f"Vidēji {sum(scores) / len(scores) if scores else 0:.2f} | "
                f"Labākais {max(scores, default=0)} | epsilon {self.epsilon:.3f}"
            )
        )

    def save_four_report(self):
        data = {}
        for map_name, state in self.states.items():
            scores = state["scores"]
            data[map_name] = {
                "games": len(scores),
                "scores": scores[-1000:],
                "average": sum(scores) / len(scores) if scores else 0,
                "best": max(scores, default=0),
            }
        data["q_states"] = len(self.q_table)
        data["epsilon"] = self.epsilon
        (self.report_dir / "data.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def update(self):
        steps_per_map = self.speed.get()
        for _ in range(steps_per_map):
          for map_name in MAPS:
            state = self.states[map_name]
            env = state["env"]
            view = state["view"]

            if env.done:
                state["scores"].append(env.score)
                state["game"] += 1
                env = SnakeEnv(map_name, 42 + state["game"])
                view = env.reset()
                state["env"] = env
                state["view"] = view
            else:
                state_value = features(view)
                values = self.q_table.setdefault(state_value, [0.0, 0.0, 0.0])
                safe_actions = [
                    action
                    for action in ACTIONS
                    if not is_deadly(view, next_cell(view, action))
                ]
                if self.rng.random() < self.epsilon:
                    action = self.rng.choice(safe_actions or list(ACTIONS))
                else:
                    choices = safe_actions or list(ACTIONS)
                    action = max(choices, key=lambda item: (values[item], -item))

                previous_view = view
                view, reward, done = env.step(action)
                state["view"] = view
                next_state = features(view)
                next_values = self.q_table.get(next_state, [0.0, 0.0, 0.0])
                reward = shaped_reward(previous_view, view, reward, done)
                target = reward if done else reward + GAMMA * max(next_values)
                values[action] += ALPHA * (target - values[action])

            self.draw(map_name)
            self.update_status(map_name)

        total_games = sum(len(state["scores"]) for state in self.states.values())
        self.epsilon = EPSILON_END + (EPSILON_START - EPSILON_END) * math.exp(
            -total_games / 400
        )
        if total_games % 20 == 0:
            self.save_four_report()
        self.root.after(max(1, 101 - self.speed.get()), self.update)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    FourSnakeLive().run()
