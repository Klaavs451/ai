import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

import agent
from snake_env import SnakeEnv


class KlavsSnakeTests(unittest.TestCase):
    def test_agent_contract(self):
        env = SnakeEnv("karte_1", 42)
        action = agent.act(env.reset())
        self.assertIn(action, (0, 1, 2))

    def test_q_table_is_optional_for_import(self):
        table = agent.load_q_table()
        self.assertIsInstance(table, dict)


if __name__ == "__main__":
    unittest.main()
