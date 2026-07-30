from kubernetes import client
from k8s_client import is_mock, get_core_v1
import logging

logger = logging.getLogger(__name__)

MOCK_PODS = [
    {
        "name": "web-frontend-7d8f9c6b5-x2k4j",
        "namespace": "production",
        "status": "Running",
        "restarts": 0,
        "containers": 2,
        "ready": "2/2",
        "node": "kind-worker",
        "age": "3d",
    },
    {
        "name": "api-server-5c9b8d7f4-m3n2p",
        "namespace": "production",
        "status": "CrashLoopBackOff",
        "restarts": 15,
        "containers": 1,
        "ready": "0/1",
        "node": "kind-worker2",
        "age": "1d",
    },
    {
        "name": "redis-cache-6b7c8d9e4-q1w2e",
        "namespace": "production",
        "status": "Running",
        "restarts": 0,
        "containers": 1,
        "ready": "1/1",
        "node": "kind-worker",
        "age": "5d",
    },
    {
        "name": "payment-service-8f9a0b1c2-r4t5y",
        "namespace": "production",
        "status": "OOMKilled",
        "restarts": 3,
        "containers": 1,
        "ready": "0/1",
        "node": "kind-control-plane",
        "age": "12h",
    },
    {
        "name": "auth-service-3d4e5f6g7-u8i9o",
        "namespace": "production",
        "status": "ImagePullBackOff",
        "restarts": 0,
        "containers": 1,
        "ready": "0/1",
        "node": "kind-worker2",
        "age": "6h",
    },
    {
        "name": "notification-svc-1a2b3c4d5-z6x7c",
        "namespace": "production",
        "status": "Pending",
        "restarts": 0,
        "containers": 1,
        "ready": "0/1",
        "node": "",
        "age": "45m",
    },
    {
        "name": "metrics-collector-9h0j1k2l3-v4b5n",
        "namespace": "monitoring",
        "status": "Running",
        "restarts": 0,
        "containers": 1,
        "ready": "1/1",
        "node": "kind-worker",
        "age": "7d",
    },
]


def get_all_pods(namespace: str | None = None) -> list[dict]:
    if is_mock():
        pods = MOCK_PODS
        if namespace:
            pods = [p for p in pods if p["namespace"] == namespace]
        return pods

    v1 = get_core_v1()
    if namespace:
        ret = v1.list_namespaced_pod(namespace)
    else:
        ret = v1.list_pod_for_all_namespaces()

    pods = []
    for item in ret.items:
        restarts = sum(cs.restart_count for cs in (item.status.container_statuses or []))
        containers = len(item.spec.containers)
        ready = sum(1 for cs in (item.status.container_statuses or []) if cs.ready)
        pods.append(
            {
                "name": item.metadata.name,
                "namespace": item.metadata.namespace,
                "status": item.status.phase,
                "restarts": restarts,
                "containers": containers,
                "ready": f"{ready}/{containers}",
                "node": item.spec.node_name or "",
                "age": str(item.metadata.creation_timestamp),
            }
        )
    return pods


def get_pod_details(pod_name: str, namespace: str) -> dict | None:
    if is_mock():
        for p in MOCK_PODS:
            if p["name"] == pod_name and p["namespace"] == namespace:
                return p
        return None

    v1 = get_core_v1()
    try:
        item = v1.read_namespaced_pod(pod_name, namespace)
        restarts = sum(cs.restart_count for cs in (item.status.container_statuses or []))
        containers = len(item.spec.containers)
        ready = sum(1 for cs in (item.status.container_statuses or []) if cs.ready)
        return {
            "name": item.metadata.name,
            "namespace": item.metadata.namespace,
            "status": item.status.phase,
            "restarts": restarts,
            "containers": containers,
            "ready": f"{ready}/{containers}",
            "node": item.spec.node_name or "",
            "age": str(item.metadata.creation_timestamp),
        }
    except Exception as e:
        logger.error(f"Error getting pod {pod_name}: {e}")
        return None