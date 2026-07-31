import json
from datetime import datetime
from agents.llm import analyze
from models.schemas import NodeReport, Severity

logger = __import__("logging").getLogger(__name__)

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
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse node analysis: {e}")
        return []