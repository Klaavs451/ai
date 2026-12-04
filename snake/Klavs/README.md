# Klavs Snake

Q-learning agent for the four tournament maps. `agent.py` loads the adjacent
`q_table.json` at import time; importing it never starts training.

## Run

```powershell
cd snake\Klavs
python train.py
python ..\tournament.py
python live.py
python live_four.py
python live_lab.py
```

`train.py` trains 300,000 episodes by default using 256 interleaved
environments and seeds separate from the tournament. Use `--episodes N` to
change the training budget or `--sequential` to run one environment.
`--continue-training --episodes N` warm-starts from the current `q_table.json`
instead of discarding what the snake has already learned.

After training, run `python ..\tournament.py` and keep the new table only if
its measured average improves. The current checked-in baseline averages 8.7
apples across the official 80-game tournament; this is well above random but
below the current 38.7-apples benchmark.

## Policy and training

The Q-table state describes immediate collision risk, food direction and
distance, snake length, short free-space rays, and the number of open cells
after each candidate move. Training and play prune moves that collide now, and
prefer moves with at least one open continuation when available. The remaining
choice is made from learned Q-values. The agent does not search for routes.
Training rotates through `karte_1`, `karte_2`, `karte_3`, and `karte_klavs`;
the tournament evaluates seeds 42–61, separate from training.
