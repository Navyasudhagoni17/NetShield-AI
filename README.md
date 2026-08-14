# NetShield AI — Network Anomaly Detection & Threat Monitoring System

An AI-powered platform that continuously analyzes network traffic, detects anomalies,
predicts intrusions, classifies attack types, scores risk, and manages alerts through
a centralized SOC dashboard — built to the project brief's architecture and tech stack.

## Tech stack (as specified in the brief)

| Layer | Technology |
|---|---|
| Backend | Python (FastAPI) |
| Frontend | React.js (Vite) + Tailwind CSS |
| Database | PostgreSQL (SQLite for local dev) |
| AI / ML | Scikit-learn (Isolation Forest), XGBoost, Pandas, NumPy |
| Auth | JWT Authentication, Role-Based Access Control |
| Charts | Recharts (Chart.js-equivalent) |
| Deployment | Docker, Docker Compose |

## Modules implemented (mapped to the brief's Section 4)

1. **User Management Module** — registration/login, JWT auth, role-based access
   (admin/analyst), audit logging.
2. **Network Monitoring Module** — traffic ingestion endpoint + a "simulate live
   traffic" feed that mimics packet capture using flow-level features
   (duration, byte counts, packet counts, connection counts, error rate) styled
   after the CICIDS2017 / UNSW-NB15 datasets referenced in the brief.
3. **Anomaly Detection Module** — unsupervised Isolation Forest scores every flow
   for statistical deviation from normal behavior.
4. **Intrusion Prediction Module** — supervised XGBoost classifier predicts the
   attack type (DoS, PortScan, BruteForce, Botnet) with a confidence score, feeding
   a combined 0–100 risk score.
5. **Alert Management Module** — anomalous flows automatically generate severity-
   tagged alerts (low/medium/high/critical); analysts can triage status
   (open → investigating → resolved/dismissed).
6. **Analytics Dashboard Module** — live traffic-vs-anomaly timeseries, severity
   breakdown, and top attack-type charts.
7. **AI Detection Module** — training pipeline (`backend/app/ml/train_models.py`)
   trains and persists both models; inference (`backend/app/ml/inference.py`)
   scores every incoming flow in real time.

> **Note on datasets:** CICIDS2017 and UNSW-NB15 are official multi-GB downloads
> from UNB/UNSW that need manual retrieval and license acceptance. `backend/app/data/generate_synthetic_traffic.py`
> generates data in the **exact same feature schema**, so the whole pipeline runs
> end-to-end out of the box. To use the real datasets: download the CSVs, map their
> columns to `FEATURE_COLUMNS` in that file, and re-run `train_models.py`.

## Architecture

```
React (Vite) SPA  <--JWT-->  FastAPI (JWT auth, RBAC)
                                  |
                    +-------------+--------------+
                    |             |               |
             Traffic ingest   ML pipeline     Alerts &
             / simulation   (IsolationForest   Dashboard
                              + XGBoost)        analytics
                    |
              PostgreSQL / SQLite
```

## Project structure

```
netshield-ai/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, startup (creates tables, trains models)
│   │   ├── config.py            # env-driven settings
│   │   ├── database.py          # SQLAlchemy engine/session
│   │   ├── models.py            # User, TrafficRecord, Alert, AuditLog
│   │   ├── schemas.py           # Pydantic request/response models
│   │   ├── auth.py              # JWT + password hashing + RBAC
│   │   ├── routers/             # auth, traffic, alerts, dashboard endpoints
│   │   ├── ml/                  # train_models.py, inference.py
│   │   └── data/                # synthetic CICIDS-style traffic generator
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── pages/                # Login, Register, Dashboard, TrafficMonitor, Alerts
│   │   ├── components/           # Layout, StatCard, SeverityBadge, ProtectedRoute
│   │   ├── context/AuthContext.jsx
│   │   └── api/client.js
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
└── README.md
```

## Running locally (VS Code) — no Docker needed

### 1. Backend

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
copy .env.example .env        # Windows
# cp .env.example .env        # macOS/Linux

uvicorn app.main:app --reload --port 8000
```

The API is now live at `http://localhost:8000` (interactive docs at `/docs`).
On first run it automatically creates the database tables, trains the ML models
(takes ~10–20 seconds), and bootstraps an admin account:
`admin@netshield.ai / Admin@123`.

### 2. Frontend (new terminal)

```bash
cd frontend
npm install
copy .env.example .env        # Windows
# cp .env.example .env        # macOS/Linux

npm run dev
```

Open `http://localhost:5173`, sign in with the admin account (or register a new
analyst), then click **"Simulate live traffic batch"** on the dashboard to generate
traffic, anomalies, and alerts.

## Running with Docker (matches the brief's deployment requirement)

```bash
docker compose up --build
```

- Frontend → `http://localhost:3000`
- Backend API → `http://localhost:8000/docs`
- PostgreSQL → `localhost:5432`

## Retraining the ML models

```bash
cd backend
python -m app.ml.train_models
```

This regenerates synthetic training data, retrains the Isolation Forest and
XGBoost classifier, prints a classification report, and saves the models to
`backend/app/ml/saved_models/`.

## Performance metrics tracked (Section 8 of the brief)

- **AI model**: accuracy, precision, recall, F1-score (printed by `train_models.py`)
- **Security**: threat detection rate, alert severity distribution, attack
  classification confidence — visible on the Dashboard
- **System**: traffic processing is synchronous per request (<100ms typical for a
  single flow); the simulate-batch endpoint processes 25–30 flows per call

## Roadmap for full parity with the original brief

The brief's 8-week milestones describe an SOC-grade platform. This build
delivers a working, submittable end-to-end version of every module. If you want
to extend it further before submission, the natural next steps are:
- Swap synthetic data for real CICIDS2017/UNSW-NB15 CSVs
- Add Wireshark/Zeek PCAP ingestion instead of the simulated feed
- Add SIEM/webhook integrations (Slack/email notifications on critical alerts)
- Add a deep-learning model (LSTM/DNN) alongside XGBoost for the intrusion
  prediction module, as mentioned in the architecture diagram
