import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

import agent
import train
from snake_env import ACTIONS, SnakeEnv, is_deadly, next_cell


class KlavsSnakeTests(unittest.TestCase):
    def test_agent_contract(self):
        env = SnakeEnv("karte_1", 42)
        action = agent.act(env.reset())
        self.assertIn(action, (0, 1, 2))

    def test_q_table_is_optional_for_import(self):
        table = agent.load_q_table()
        self.assertIsInstance(table, dict)

    def test_agent_and_trainer_use_identical_features(self):
        for map_name in ("karte_1", "karte_2", "karte_3", "karte_klavs"):
            view = SnakeEnv(map_name, 42).view()
            self.assertEqual(agent.features(view), train.features(view))
            self.assertEqual(agent.safe_actions(view), train.safe_actions(view))

    def test_agent_avoids_immediate_collisions_when_possible(self):
        for map_name in ("karte_1", "karte_2", "karte_3", "karte_klavs"):
            env = SnakeEnv(map_name, 42)
            for _ in range(50):
                view = env.view()
                action = agent.act(view)
                safe_actions = [
                    candidate for candidate in ACTIONS
                    if not is_deadly(view, next_cell(view, candidate))
                ]
                if safe_actions:
                    self.assertIn(action, safe_actions)
                self.assertIn(action, agent.safe_actions(view))
                _, _, done = env.step(action)
                if done:
                    break


if __name__ == "__main__":
    unittest.main()
