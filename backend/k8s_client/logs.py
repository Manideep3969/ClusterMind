from k8s_client import is_mock, get_core_v1
import logging

logger = logging.getLogger(__name__)

MOCK_LOGS = {
    ("api-server-5c9b8d7f4-m3n2p", "production"): """2024-01-15 10:23:01 ERROR [main] Connection refused to database host db-service:5432
2024-01-15 10:23:02 ERROR [main] Retrying connection... attempt 1/3
2024-01-15 10:23:03 ERROR [main] Connection refused to database host db-service:5432
2024-01-15 10:23:04 ERROR [main] Retrying connection... attempt 2/3
2024-01-15 10:23:05 ERROR [main] Connection refused to database host db-service:5432
2024-01-15 10:23:06 FATAL [main] Max retry attempts exceeded. Shutting down.
2024-01-15 10:23:07 WARN  [health] Health check failed
2024-01-15 10:23:08 INFO  [main] Container restarting...
""",
    ("payment-service-8f9a0b1c2-r4t5y", "production"): """2024-01-15 08:15:00 INFO  [main] Starting payment service v2.1.3
2024-01-15 08:15:01 INFO  [main] Allocating 512MB heap
2024-01-15 08:15:30 WARN  [gc] GC pause exceeded 500ms (actual: 1.2s)
2024-01-15 08:16:00 WARN  [gc] GC pause exceeded 500ms (actual: 2.1s)
2024-01-15 08:16:30 ERROR [oom] Out of memory: heap space exhausted
2024-01-15 08:16:31 FATAL [main] Process killed (OOM)
""",
    ("web-frontend-7d8f9c6b5-x2k4j", "production"): """2024-01-15 09:00:00 INFO  [main] Server started on port 3000
2024-01-15 09:00:01 INFO  [main] Health check endpoint ready
2024-01-15 09:00:02 INFO  [main] Connected to API gateway
2024-01-15 09:00:03 INFO  [metrics] Request latency: 45ms avg
""",
    ("auth-service-3d4e5f6g7-u8i9o", "production"): """2024-01-15 07:00:00 ERROR [pull] Failed to pull image auth-service:v3.0.0: image not found
2024-01-15 07:00:05 ERROR [pull] Back-off pulling image auth-service:v3.0.0
2024-01-15 07:00:10 ERROR [pull] ImagePullBackOff: Back-off pulling image auth-service:v3.0.0
""",
}


def get_pod_logs(pod_name: str, namespace: str, tail_lines: int = 100) -> str:
    if is_mock():
        return MOCK_LOGS.get((pod_name, namespace), "No logs available for this pod.")

    v1 = get_core_v1()
    try:
        logs = v1.read_namespaced_pod_log(
            name=pod_name, namespace=namespace, tail_lines=tail_lines
        )
        return logs
    except Exception as e:
        logger.error(f"Error getting logs for {pod_name}: {e}")
        return f"Error retrieving logs: {e}"


def get_pod_events(pod_name: str, namespace: str) -> list[dict]:
    if is_mock():
        return [
            {
                "type": "Warning",
                "reason": "BackOff",
                "message": f"Back-off restarting failed container in pod {pod_name}",
                "count": 15,
                "last_timestamp": "2024-01-15T10:23:08Z",
            }
        ]

    v1 = get_core_v1()
    try:
        events = v1.list_namespaced_event(
            namespace, field_selector=f"involvedObject.name={pod_name}"
        )
        result = []
        for e in events.items:
            result.append(
                {
                    "type": e.type,
                    "reason": e.reason,
                    "message": e.message,
                    "count": e.count,
                    "last_timestamp": str(e.last_timestamp),
                }
            )
        return result
    except Exception as e:
        logger.error(f"Error getting events for {pod_name}: {e}")
        return []