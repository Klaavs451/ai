import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from snake_env import ACTIONS, View, is_deadly, next_cell

AGENT_NAME = "Klavs"
Q_TABLE_PATH = HERE / "q_table.json"


def load_q_table():
    if not Q_TABLE_PATH.is_file():
        return {}
    with Q_TABLE_PATH.open("r", encoding="utf-8") as handle:
        return {tuple(int(value) for value in key.split(",")): values
                for key, values in json.load(handle).items()}


_q_table = load_q_table()


def features(view):
    head_row, head_column = view.snake[0]
    food_row, food_column = view.food or view.snake[0]
    danger = tuple(int(is_deadly(view, next_cell(view, action))) for action in ACTIONS)
    heading = tuple(int(view.direction == direction) for direction in range(4))
    food = (
        int(food_row < head_row),
        int(food_column > head_column),
        int(food_row > head_row),
        int(food_column < head_column),
    )
    distance = min(9, abs(food_row - head_row) + abs(food_column - head_column))
    length_bucket = min(9, len(view.snake) // 3)
    tail_r, tail_c = view.snake[-1]
    tail_distance = min(9, abs(tail_r - head_row) + abs(tail_c - head_column))
    free_adjacent = sum(
        1
        for dr, dc in ((-1, 0), (0, 1), (1, 0), (0, -1))
        if (head_row + dr, head_column + dc) not in view.walls
        and (head_row + dr, head_column + dc) not in view.snake
        and 0 <= head_row + dr < view.height
        and 0 <= head_column + dc < view.width
    )
    head = view.snake[0]
    blocked = set(view.walls) | set(view.snake[:-1])
    stack = [head]
    reachable = set()
    while stack:
        row, column = stack.pop()
        if (row, column) in reachable or (row, column) in blocked:
            continue
        if not (0 <= row < view.height and 0 <= column < view.width):
            continue
        reachable.add((row, column))
        stack.extend(((row - 1, column), (row + 1, column),
                      (row, column - 1), (row, column + 1)))
    free_ratio = min(9, len(reachable) // max(1, (view.height * view.width // 10)))
    return danger + heading + food + (
        distance,
        length_bucket,
        tail_distance,
        free_adjacent,
        free_ratio,
    )


def safe_actions(view):
    legal = [action for action in ACTIONS
             if not is_deadly(view, next_cell(view, action))]
    with_continuation = []
    for action in legal:
        cell = next_cell(view, action)
        snake = (cell,) + (view.snake if cell == view.food else view.snake[:-1])
        direction = (view.direction + (0, 1, -1)[action]) % 4
        following_view = View(
            view.height, view.width, view.walls, snake, view.food, direction
        )
        if any(not is_deadly(following_view, next_cell(following_view, following))
               for following in ACTIONS):
            with_continuation.append(action)
    return with_continuation or legal or list(ACTIONS)


def act(view):
    state = features(view)
    values = _q_table.get(state)
    choices = safe_actions(view)
    if values is None:
        return choices[0]
    return max(choices, key=lambda action: (values[action], -action))
