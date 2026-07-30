import json
from datetime import datetime
from crewai import Task
from models.schemas import ClusterHealthReport, Severity


def create_orchestration_task(
    agent,
    pod_reports: list[dict],
    node_reports: list[dict],
    log_analyses: list[dict],
) -> Task:
    pod_json = json.dumps(pod_reports, indent=2)
    node_json = json.dumps(node_reports, indent=2)
    log_json = json.dumps(log_analyses, indent=2)

    healthy_pods = sum(1 for p in pod_reports if p.get("severity") == "healthy")
    unhealthy_pods = len(pod_reports) - healthy_pods
    healthy_nodes = sum(1 for n in node_reports if n.get("severity") == "healthy")
    unhealthy_nodes = len(node_reports) - healthy_nodes

    return Task(
        description=f"""
You are the Cluster Health Orchestrator. Synthesize the following agent reports into a comprehensive cluster health summary.

Pod Health Reports:
{pod_json}

Node Health Reports:
{node_json}

Log Analysis Reports:
{log_json}

Summary counts: {healthy_pods} healthy pods, {unhealthy_pods} unhealthy pods, {healthy_nodes} healthy nodes, {unhealthy_nodes} unhealthy nodes.

Your task:
1. Determine the overall cluster health severity: "critical" if any critical issues exist, "warning" if only warnings, "healthy" if all healthy
2. Correlate issues across domains (e.g., a node under memory pressure causing pod OOMKills)
3. Write a concise 2-3 sentence executive summary of the cluster state
4. Provide a prioritized list of recommendations (most urgent first)

Return your analysis as a JSON object with: overall_severity, summary, recommendations (list of strings), healthy_pods, unhealthy_pods, healthy_nodes, unhealthy_nodes
""",
        agent=agent,
        expected_output="A JSON object with overall_severity, summary, recommendations, healthy_pods, unhealthy_pods, healthy_nodes, unhealthy_nodes.",
    )


def parse_orchestration(raw_output: str, pod_reports, node_reports, log_analyses) -> ClusterHealthReport:
    try:
        text = raw_output.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0]
        data = json.loads(text)

        severity = Severity.HEALTHY
        s = data.get("overall_severity", "healthy").lower()
        if s in ("critical", "warning", "info", "healthy"):
            severity = Severity(s)

        return ClusterHealthReport(
            overall_severity=severity,
            pod_reports=pod_reports,
            node_reports=node_reports,
            log_analyses=log_analyses,
            summary=data.get("summary", ""),
            recommendations=data.get("recommendations", []),
            healthy_pods=data.get("healthy_pods", 0),
            unhealthy_pods=data.get("unhealthy_pods", 0),
            healthy_nodes=data.get("healthy_nodes", 0),
            unhealthy_nodes=data.get("unhealthy_nodes", 0),
            timestamp=datetime.utcnow(),
        )
    except json.JSONDecodeError:
        return ClusterHealthReport(
            overall_severity=Severity.WARNING,
            pod_reports=pod_reports,
            node_reports=node_reports,
            log_analyses=log_analyses,
            summary="Failed to parse orchestrator output",
            recommendations=["Retry the analysis"],
        )