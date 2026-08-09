import json
from datetime import datetime
from agents.llm import analyze
from models.schemas import NodeReport, Severity

SYSTEM_PROMPT = """You are a Kubernetes Node Health Analyst. Analyze node conditions and metrics.
You must respond with ONLY valid JSON, no markdown formatting, no code blocks, just raw JSON."""

ANALYSIS_PROMPT = """Analyze the following Kubernetes node data and metrics to identify node-level health issues.

Node Data:
{nodes_json}

Node Metrics:
{metrics_json}

For each node, determine:
1. Whether it is healthy or has issues
2. The severity level: "critical" for NotReady, "warning" for pressure conditions, "healthy" for Ready with no pressure
3. Specific issues found
4. A specific, actionable recommendation

Return a JSON array where each element has: name, status, severity, conditions (list), cpu_usage_percent, memory_usage_percent, issues (list of strings), recommendation"""


def analyze_nodes(nodes_data: list[dict], metrics_data: dict | None = None) -> list[NodeReport]:
    if not nodes_data:
        return []

    prompt = ANALYSIS_PROMPT.format(
        nodes_json=json.dumps(nodes_data, indent=2),
        metrics_json=json.dumps(metrics_data, indent=2) if metrics_data else "No metrics available",
    )
    raw = analyze(prompt, SYSTEM_PROMPT)

    if raw is None:
        return _rule_based_node_analysis(nodes_data, metrics_data)

    try:
        text = raw.strip()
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
        return _rule_based_node_analysis(nodes_data, metrics_data)


def _rule_based_node_analysis(nodes_data: list[dict], metrics_data: dict | None = None) -> list[NodeReport]:
    node_metrics = {}
    if metrics_data and "nodes" in metrics_data:
        node_metrics = metrics_data["nodes"]

    reports = []
    for node in nodes_data:
        issues = []
        severity = Severity.HEALTHY
        recommendation = ""
        name = node.get("name", "unknown")
        status = node.get("status", "Unknown")
        conditions = node.get("conditions", [])
        unschedulable = node.get("unschedulable", False)

        cpu_pct = None
        mem_pct = None
        if name in node_metrics:
            cpu_pct = node_metrics[name].get("cpu_percent")
            mem_pct = node_metrics[name].get("memory_percent")

        if status != "Ready":
            severity = Severity.CRITICAL
            issues.append(f"Node is {status} - not available for workload scheduling")
            recommendation = "Check node status with `kubectl describe node`. Ensure kubelet is running and network connectivity is intact."
        elif any("MemoryPressure=True" in c for c in conditions):
            severity = Severity.WARNING
            issues.append("Node is under memory pressure")
            recommendation = "Consider adding more node capacity or migrating workloads. Check for memory-hungry pods."
        elif any("DiskPressure=True" in c for c in conditions):
            severity = Severity.WARNING
            issues.append("Node is under disk pressure")
            recommendation = "Clean up unused images and volumes. Consider increasing disk capacity."
        elif any("PIDPressure=True" in c for c in conditions):
            severity = Severity.WARNING
            issues.append("Node is under PID pressure")
            recommendation = "Too many processes on the node. Consider pod density limits or adding nodes."
        else:
            severity = Severity.HEALTHY
            issues.append("Node is healthy")
            recommendation = "No action needed."

        if unschedulable:
            if severity == Severity.HEALTHY:
                severity = Severity.INFO
            issues.append("Node is cordoned (unschedulable)")
            recommendation = "Uncordon with `kubectl uncordon` when maintenance is complete."

        if cpu_pct is not None and cpu_pct > 80:
            if severity == Severity.HEALTHY:
                severity = Severity.WARNING
            issues.append(f"High CPU usage: {cpu_pct:.1f}%")
            recommendation = "Scale workloads or add node capacity."
        if mem_pct is not None and mem_pct > 85:
            if severity == Severity.HEALTHY:
                severity = Severity.WARNING
            issues.append(f"High memory usage: {mem_pct:.1f}%")
            recommendation = "Investigate memory-hungry pods or add capacity."

        reports.append(NodeReport(
            name=name, status=status, conditions=conditions,
            cpu_usage_percent=cpu_pct, memory_usage_percent=mem_pct,
            severity=severity, issues=issues,
            recommendation=recommendation, timestamp=datetime.utcnow(),
        ))
    return reports