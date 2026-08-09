import json
from datetime import datetime
from agents.llm import analyze
from models.schemas import ClusterHealthReport, PodReport, NodeReport, LogAnalysis, Severity

logger = __import__("logging").getLogger(__name__)

SYSTEM_PROMPT = """You are a Kubernetes Cluster Health Orchestrator. Synthesize findings from multiple agents into a comprehensive cluster health report.
You must respond with ONLY valid JSON, no markdown formatting, no code blocks, just raw JSON."""

ORCHESTRATION_PROMPT = """Synthesize the following agent reports into a comprehensive cluster health summary.

Pod Health Reports:
{pod_json}

Node Health Reports:
{node_json}

Log Analysis Reports:
{log_json}

Summary counts: {healthy_pods} healthy pods, {unhealthy_pods} unhealthy pods, {healthy_nodes} healthy nodes, {unhealthy_nodes} unhealthy nodes.

Determine:
1. The overall cluster health severity: "critical" if any critical issues, "warning" if only warnings, "healthy" if all healthy
2. Correlate issues across domains (e.g., node memory pressure causing pod OOMKills)
3. Write a concise 2-3 sentence executive summary
4. Provide a prioritized list of recommendations (most urgent first)

Return a JSON object with: overall_severity, summary, recommendations (list of strings), healthy_pods, unhealthy_pods, healthy_nodes, unhealthy_nodes"""


def orchestrate(pod_reports: list[dict], node_reports: list[dict], log_analyses: list[dict]) -> ClusterHealthReport:
    healthy_pods = sum(1 for p in pod_reports if p.get("severity") == "healthy")
    unhealthy_pods = len(pod_reports) - healthy_pods
    healthy_nodes = sum(1 for n in node_reports if n.get("severity") == "healthy")
    unhealthy_nodes = len(node_reports) - healthy_nodes

    prompt = ORCHESTRATION_PROMPT.format(
        pod_json=json.dumps(pod_reports, indent=2),
        node_json=json.dumps(node_reports, indent=2),
        log_json=json.dumps(log_analyses, indent=2),
        healthy_pods=healthy_pods,
        unhealthy_pods=unhealthy_pods,
        healthy_nodes=healthy_nodes,
        unhealthy_nodes=unhealthy_nodes,
    )
    raw = analyze(prompt, SYSTEM_PROMPT)

    if raw is None:
        return _rule_based_orchestrate(pod_reports, node_reports, log_analyses)

    try:
        text = raw.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0]
        data = json.loads(text)

        if isinstance(data, list):
            raise ValueError("Orchestrator returned a list instead of dict")

        severity = Severity.HEALTHY
        s = data.get("overall_severity", "healthy").lower()
        if s in ("critical", "warning", "info", "healthy"):
            severity = Severity(s)

        pod_report_objs = [PodReport(**p) for p in pod_reports] if pod_reports else []
        node_report_objs = [NodeReport(**n) for n in node_reports] if node_reports else []
        log_analysis_objs = [LogAnalysis(**a) for a in log_analyses] if log_analyses else []

        return ClusterHealthReport(
            overall_severity=severity,
            pod_reports=pod_report_objs,
            node_reports=node_report_objs,
            log_analyses=log_analysis_objs,
            summary=data.get("summary", ""),
            recommendations=data.get("recommendations", []),
            healthy_pods=data.get("healthy_pods", healthy_pods),
            unhealthy_pods=data.get("unhealthy_pods", unhealthy_pods),
            healthy_nodes=data.get("healthy_nodes", healthy_nodes),
            unhealthy_nodes=data.get("unhealthy_nodes", unhealthy_nodes),
            timestamp=datetime.utcnow(),
        )
    except (json.JSONDecodeError, ValueError) as e:
        logger.error(f"Failed to parse orchestration: {e}")
        return _rule_based_orchestrate(pod_reports, node_reports, log_analyses)


def _rule_based_orchestrate(pod_reports: list[dict], node_reports: list[dict], log_analyses: list[dict]) -> ClusterHealthReport:
    pod_objs = [PodReport(**p) for p in pod_reports] if pod_reports else []
    node_objs = [NodeReport(**n) for n in node_reports] if node_reports else []
    log_objs = [LogAnalysis(**a) for a in log_analyses] if log_analyses else []

    healthy_pods = sum(1 for p in pod_objs if p.severity == Severity.HEALTHY)
    unhealthy_pods = len(pod_objs) - healthy_pods
    healthy_nodes = sum(1 for n in node_objs if n.severity == Severity.HEALTHY)
    unhealthy_nodes = len(node_objs) - healthy_nodes

    severities = [p.severity for p in pod_objs] + [n.severity for n in node_objs] + [a.severity for a in log_objs]

    if Severity.CRITICAL in severities:
        overall = Severity.CRITICAL
    elif Severity.WARNING in severities:
        overall = Severity.WARNING
    elif Severity.INFO in severities:
        overall = Severity.INFO
    else:
        overall = Severity.HEALTHY

    recommendations = []
    for p in pod_objs:
        if p.severity in (Severity.CRITICAL, Severity.WARNING) and p.recommendation:
            recommendations.append(f"[Pod/{p.name}] {p.recommendation}")
    for n in node_objs:
        if n.severity in (Severity.CRITICAL, Severity.WARNING) and n.recommendation:
            recommendations.append(f"[Node/{n.name}] {n.recommendation}")
    for a in log_objs:
        if a.severity in (Severity.CRITICAL, Severity.WARNING) and a.recommendation:
            recommendations.append(f"[Log/{a.pod_name}] {a.recommendation}")

    summary_parts = []
    if unhealthy_pods > 0:
        summary_parts.append(f"{unhealthy_pods} pod(s) have issues")
    if unhealthy_nodes > 0:
        summary_parts.append(f"{unhealthy_nodes} node(s) have issues")
    if not summary_parts:
        summary = "All pods and nodes are healthy."
    else:
        summary = ". ".join(summary_parts) + "."
    if overall == Severity.CRITICAL:
        summary += " Critical issues require immediate attention."
    elif overall == Severity.WARNING:
        summary += " Warnings should be investigated."

    return ClusterHealthReport(
        overall_severity=overall,
        pod_reports=pod_objs,
        node_reports=node_objs,
        log_analyses=log_objs,
        summary=summary,
        recommendations=recommendations[:10],
        healthy_pods=healthy_pods,
        unhealthy_pods=unhealthy_pods,
        healthy_nodes=healthy_nodes,
        unhealthy_nodes=unhealthy_nodes,
        timestamp=datetime.utcnow(),
    )