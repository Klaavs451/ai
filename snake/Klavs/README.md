# Klava čūska

Q-learning čūskas bāzes implementācija turnīram.

## Palaišana

```powershell
cd snake\Klavs
python train.py
python live.py
python live_four.py
python live_lab.py
python ..\tournament.py
```

## Implementācija

- Q tabula tiek saglabāta `q_table.json`.
- Aģents izmanto tikai `basic_features(view)` un mācīto Q tabulu.
- Treniņš izmanto epizodes ar mazinātu epsilon, reproducējamu seed=42
  un kartes `karte_1`, `karte_2`, `karte_3`.
