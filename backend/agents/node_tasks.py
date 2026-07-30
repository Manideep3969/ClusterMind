import json
from datetime import datetime
from crewai import Task
from models.schemas import NodeReport, Severity


def create_node_analysis_task(agent, nodes_data: list[dict], metrics_data: dict | None = None) -> Task:
    nodes_json = json.dumps(nodes_data, indent=2)
    metrics_json = json.dumps(metrics_data, indent=2) if metrics_data else "No metrics available"

    return Task(
        description=f"""
Analyze the following Kubernetes node data and metrics to identify all node-level health issues.

Node Data:
{nodes_json}

Node Metrics:
{metrics_json}

For each node, determine:
1. Whether it is healthy or has issues
2. The severity level: "critical" for NotReady nodes, "warning" for nodes under memory/disk/PID pressure, "healthy" for Ready nodes with no pressure
3. Specific issues found (e.g., "Node NotReady", "MemoryPressure detected", "DiskPressure detected", "Cordoned/Unschedulable")
4. A specific, actionable recommendation to fix the issue

Return your analysis as a JSON array where each element has: name, status, severity, conditions (list), cpu_usage_percent, memory_usage_percent, issues (list of strings), recommendation
""",
        agent=agent,
        expected_output="A JSON array of node health reports with name, status, severity, conditions, cpu_usage_percent, memory_usage_percent, issues, and recommendation fields.",
    )


def parse_node_analysis(raw_output: str) -> list[NodeReport]:
    try:
        text = raw_output.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0]
        data = json.loads(text)
        if isinstance(data, dict):
            data = [data]

        reports = []
        for item in data:
            severity = Severity.HEALTHY
            s = item.get("severity", "healthy").lower()
            if s in ("critical", "warning", "info", "healthy"):
                severity = Severity(s)

            reports.append(
                NodeReport(
                    name=item.get("name", "unknown"),
                    status=item.get("status", "Unknown"),
                    severity=severity,
                    conditions=item.get("conditions", []),
                    cpu_usage_percent=item.get("cpu_usage_percent"),
                    memory_usage_percent=item.get("memory_usage_percent"),
                    issues=item.get("issues", []),
                    recommendation=item.get("recommendation", ""),
                    timestamp=datetime.utcnow(),
                )
            )
        return reports
    except json.JSONDecodeError:
        return []