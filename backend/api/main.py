import logging
import asyncio
import json
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from api.websocket import websocket_endpoint, ConnectionManager
from k8s_client.pods import get_all_pods
from k8s_client.nodes import get_all_nodes
from k8s_client.metrics import get_node_metrics
from agents.crew import ClusterHealthCrew
from config import SCAN_INTERVAL_SECONDS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

manager = ConnectionManager()
crew = ClusterHealthCrew()
_scan_task = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _scan_task
    _scan_task = asyncio.create_task(periodic_scan())
    yield
    if _scan_task:
        _scan_task.cancel()


app = FastAPI(
    title="K8s Agent Watch",
    description="AI-Powered Kubernetes Cluster Health Monitor",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def periodic_scan():
    while True:
        try:
            logger.info("Starting periodic cluster health scan...")
            report = await asyncio.to_thread(crew.run)
            report_json = report.model_dump(mode="json")
            await manager.broadcast(json.dumps(report_json))
            logger.info(f"Scan complete. Overall severity: {report.overall_severity}")
        except Exception as e:
            logger.error(f"Scan failed: {e}")
        await asyncio.sleep(SCAN_INTERVAL_SECONDS)


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/pods")
async def list_pods(namespace: str | None = None):
    try:
        return get_all_pods(namespace)
    except Exception as e:
        logger.error(f"Failed to get pods: {e}")
        return {"error": str(e), "data": []}


@app.get("/api/nodes")
async def list_nodes():
    try:
        return get_all_nodes()
    except Exception as e:
        logger.error(f"Failed to get nodes: {e}")
        return {"error": str(e), "data": []}


@app.get("/api/metrics")
async def get_metrics():
    try:
        return get_node_metrics()
    except Exception as e:
        logger.error(f"Failed to get metrics: {e}")
        return {"error": str(e), "data": {}}


@app.post("/api/scan")
async def trigger_scan():
    try:
        report = await asyncio.to_thread(crew.run)
        return report.model_dump(mode="json")
    except Exception as e:
        return {"error": str(e)}


@app.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    await websocket_endpoint(websocket)