import httpx
import logging
from config import OLLAMA_BASE_URL

logger = logging.getLogger(__name__)

MOCK_METRICS = {
    "nodes": {
        "kind-control-plane": {"cpu_percent": 35.2, "memory_percent": 62.1},
        "kind-worker": {"cpu_percent": 78.5, "memory_percent": 91.3},
        "kind-worker2": {"cpu_percent": 45.0, "memory_percent": 55.8},
    },
    "pods": {
        "production/web-frontend-7d8f9c6b5-x2k4j": {"cpu_percent": 12.3, "memory_percent": 34.5},
        "production/api-server-5c9b8d7f4-m3n2p": {"cpu_percent": 2.1, "memory_percent": 8.9},
        "production/redis-cache-6b7c8d9e4-q1w2e": {"cpu_percent": 5.4, "memory_percent": 45.2},
        "production/payment-service-8f9a0b1c2-r4t5y": {"cpu_percent": 0.0, "memory_percent": 0.0},
        "production/auth-service-3d4e5f6g7-u8i9o": {"cpu_percent": 0.0, "memory_percent": 0.0},
    },
}


def get_node_metrics() -> dict:
    try:
        resp = httpx.get(f"{OLLAMA_BASE_URL.replace('11434', '10250')}/metrics", timeout=5)
        if resp.status_code == 200:
            return _parse_metrics(resp.text)
    except Exception:
        pass

    from k8s_client import is_mock

    if is_mock():
        return MOCK_METRICS

    return _get_metrics_from_api()


def _get_metrics_from_api() -> dict:
    try:
        from kubernetes import client, config

        config.load_kube_config()
        api = client.CustomObjectsApi()
        node_metrics = api.list_cluster_custom_object("metrics.k8s.io", "v1beta1", "nodes")
        pod_metrics = api.list_cluster_custom_object("metrics.k8s.io", "v1beta1", "pods")

        result = {"nodes": {}, "pods": {}}

        for nm in node_metrics.get("items", []):
            name = nm["metadata"]["name"]
            cpu = nm.get("usage", {}).get("cpu", "0")
            memory = nm.get("usage", {}).get("memory", "0")
            result["nodes"][name] = {
                "cpu": cpu,
                "memory": memory,
            }

        for pm in pod_metrics.get("items", []):
            name = pm["metadata"]["name"]
            ns = pm["metadata"]["namespace"]
            key = f"{ns}/{name}"
            result["pods"][key] = {}
            for container in pm.get("containers", []):
                result["pods"][key][container["name"]] = {
                    "cpu": container.get("usage", {}).get("cpu", "0"),
                    "memory": container.get("usage", {}).get("memory", "0"),
                }

        return result
    except Exception as e:
        logger.warning(f"Could not fetch metrics from API: {e}")
        return MOCK_METRICS


def _parse_metrics(raw_text: str) -> dict:
    return MOCK_METRICS