from k8s_client import is_mock, get_core_v1
import logging

logger = logging.getLogger(__name__)

MOCK_NODES = [
    {
        "name": "kind-control-plane",
        "status": "Ready",
        "conditions": ["Ready=True", "MemoryPressure=False", "DiskPressure=False", "PIDPressure=False"],
        "cpu_capacity": "4",
        "memory_capacity": "8Gi",
        "pods_capacity": "110",
        "age": "10d",
        "unschedulable": False,
    },
    {
        "name": "kind-worker",
        "status": "Ready",
        "conditions": ["Ready=True", "MemoryPressure=True", "DiskPressure=False", "PIDPressure=False"],
        "cpu_capacity": "4",
        "memory_capacity": "8Gi",
        "pods_capacity": "110",
        "age": "10d",
        "unschedulable": False,
    },
    {
        "name": "kind-worker2",
        "status": "NotReady",
        "conditions": ["Ready=False", "MemoryPressure=False", "DiskPressure=True", "PIDPressure=False"],
        "cpu_capacity": "2",
        "memory_capacity": "4Gi",
        "pods_capacity": "110",
        "age": "10d",
        "unschedulable": True,
    },
]


def get_all_nodes() -> list[dict]:
    if is_mock():
        return MOCK_NODES

    v1 = get_core_v1()
    ret = v1.list_node()

    nodes = []
    for item in ret.items:
        conditions = []
        for c in item.status.conditions:
            conditions.append(f"{c.type}={c.status}")

        ready = any(c.type == "Ready" and c.status == "True" for c in item.status.conditions)
        unschedulable = item.spec.unschedulable or False

        nodes.append(
            {
                "name": item.metadata.name,
                "status": "Ready" if ready else "NotReady",
                "conditions": conditions,
                "cpu_capacity": item.status.capacity.get("cpu", "unknown"),
                "memory_capacity": item.status.capacity.get("memory", "unknown"),
                "pods_capacity": item.status.capacity.get("pods", "unknown"),
                "age": str(item.metadata.creation_timestamp),
                "unschedulable": unschedulable,
            }
        )
    return nodes


def get_node_details(node_name: str) -> dict | None:
    if is_mock():
        for n in MOCK_NODES:
            if n["name"] == node_name:
                return n
        return None

    v1 = get_core_v1()
    try:
        item = v1.read_node(node_name)
        conditions = []
        for c in item.status.conditions:
            conditions.append(f"{c.type}={c.status}")

        ready = any(c.type == "Ready" and c.status == "True" for c in item.status.conditions)
        unschedulable = item.spec.unschedulable or False

        return {
            "name": item.metadata.name,
            "status": "Ready" if ready else "NotReady",
            "conditions": conditions,
            "cpu_capacity": item.status.capacity.get("cpu", "unknown"),
            "memory_capacity": item.status.capacity.get("memory", "unknown"),
            "pods_capacity": item.status.capacity.get("pods", "unknown"),
            "age": str(item.metadata.creation_timestamp),
            "unschedulable": unschedulable,
        }
    except Exception as e:
        logger.error(f"Error getting node {node_name}: {e}")
        return None