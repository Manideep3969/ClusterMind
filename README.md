# K8s Agent Watch — AI-Powered Kubernetes Cluster Health Monitor

An agentic system that uses open-source AI agents to continuously monitor, diagnose, and report on Kubernetes cluster health.

## Architecture

```
┌──────────────────────────────────────────────────┐
│               Orchestrator Agent                  │
│  (Aggregates findings, correlates issues,         │
│   produces actionable recommendations)            │
└──────────┬───────────┬────────────┬──────────────┘
           │           │            │
    ┌──────▼──┐  ┌─────▼────┐  ┌───▼───────────┐
    │  Pod    │  │  Node    │  │  Log/Metric   │
    │ Health  │  │ Health   │  │  Analyzer     │
    │ Agent   │  │ Agent    │  │  Agent        │
    └─────────┘  └──────────┘  └───────────────┘
           │           │            │
           └───────────┼────────────┘
                       │
            ┌──────────▼──────────┐
            │  K8s API Server     │
            │  + Metrics Server   │
            └─────────────────────┘
```

## Tech Stack (100% Open Source)

| Component       | Technology           | License     |
|----------------|----------------------|-------------|
| Agent Framework | CrewAI              | Apache 2.0  |
| LLM            | Ollama (Llama 3.1)   | MIT         |
| K8s Runtime    | Kind                 | Apache 2.0  |
| Backend        | FastAPI              | MIT         |
| Frontend       | React + Vite         | MIT         |
| K8s Client     | kubernetes-python    | Apache 2.0  |

## Prerequisites

- Python 3.11+
- Node.js 18+
- Docker
- Kind
- Ollama (with llama3.1 model)
- kubectl

## Quick Start

```bash
# 1. Start Ollama and pull the model
ollama pull llama3.1

# 2. Create Kind cluster
./scripts/setup-kind.sh

# 3. Deploy sample workloads
kubectl apply -f k8s-manifests/

# 4. Start backend
cd backend
pip install -r requirements.txt
uvicorn api.main:app --reload --port 8000

# 5. Start frontend
cd frontend
npm install
npm run dev
```

## Project Structure

```
├── backend/
│   ├── agents/          # CrewAI agent definitions
│   │   ├── pod_health.py
│   │   ├── node_health.py
│   │   ├── log_analyzer.py
│   │   └── orchestrator.py
│   ├── api/             # FastAPI endpoints
│   │   ├── main.py
│   │   └── websocket.py
│   ├── k8s_client/      # Kubernetes API wrappers
│   │   ├── pods.py
│   │   ├── nodes.py
│   │   ├── logs.py
│   │   └── metrics.py
│   └── models/          # Pydantic models
│       └── schemas.py
├── frontend/
│   └── src/
│       ├── components/  # React components
│       ├── pages/       # Page views
│       ├── services/    # API client
│       └── hooks/       # Custom React hooks
├── scripts/            # Setup and utility scripts
├── k8s-manifests/       # Sample deployments for testing
└── docker-compose.yml
```

## How It Works

1. **Pod Health Agent** scans all pods for CrashLoopBackOff, OOMKills, image pull failures, and excessive restarts
2. **Node Health Agent** checks node readiness, CPU/memory/disk pressure, and identifies cordoned nodes
3. **Log/Metric Analyzer Agent** collects logs and metrics, detects anomalies and error patterns
4. **Orchestrator Agent** receives reports from all agents, correlates findings, and produces a prioritized health report with recommendations

All agents run locally via Ollama — no data leaves your machine.