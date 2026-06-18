# AI-Based Load Balancer (Flask + NN + Fuzzy + QUBO)

## Structure

```
backend/
  app.py
ai/
  __init__.py
  nn_model.py
  fuzzy.py
  qubo.py
```

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python .\backend\app.py
```

Server runs on `http://127.0.0.1:5000`.

## API

- `POST /predict` : predicts next load per server
- `POST /classify`: fuzzy class (Low/Medium/High) per server
- `POST /optimize`: selects best server index via QUBO-style objective
- `POST /analyze` : full pipeline (predict + classify + optimize)

## Real-time simulation (continuous load balancing)

1) Start the backend:

```powershell
python .\backend\app.py
```

2) In another terminal, run the simulator:

```powershell
python -m backend.simulation.run --duration 60 --servers 5 --rps 10 --objective imbalance --solver sa
```

Outputs:
- Console logs for each simulated request decision
- Rolling performance metrics (avg/p95 response time, throughput, load variance)
- Rotating log file at `logs/simulator.log`

### Live threaded real-time simulation (dashboard)

Start backend first, then:

```powershell
python -m backend.simulation.realtime --duration 60 --servers 5 --rps 10 --strategy qubo
```

Or train online with RL decisions:

```powershell
python -m backend.simulation.realtime --duration 60 --servers 5 --rps 10 --strategy rl
```

## Streamlit dashboard (UI)

1) Install requirements:

```powershell
pip install -r requirements.txt
```

2) Start backend:

```powershell
python .\backend\app.py
```

3) Start dashboard:

```powershell
streamlit run .\dashboard\app.py
```

Dashboard shows:
- Live server load graph
- Prediction vs actual (selected server)
- Selected server info
- System logs (recent decisions) + optional backend log tail
- Performance metrics (avg/p95 response, throughput, variance)

### Example request body

```json
{
  "server_loads": [0.22, 0.40, 0.85],
  "history": {
    "s0": [0.18, 0.20, 0.22],
    "s1": [0.35, 0.38, 0.40],
    "s2": [0.70, 0.78, 0.85]
  }
}
```

Notes:
- `server_loads` must be numbers in \([0, 1]\) (normalized utilization).
- `history` is optional. If omitted, the predictor uses a safe heuristic.

