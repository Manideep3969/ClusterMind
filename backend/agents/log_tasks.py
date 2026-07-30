import json
from datetime import datetime
from crewai import Task
from models.schemas import LogAnalysis, Severity


def create_log_analysis_task(agent, pods_data: list[dict], logs_data: dict[str, str]) -> Task:
    pods_json = json.dumps(pods_data, indent=2)
    logs_json = json.dumps(
        {k: v[:2000] for k, v in logs_data.items()}, indent=2
    )

    return Task(
        description=f"""
Analyze the following Kubernetes pod logs and pod statuses to detect error patterns and anomalies.

Pod Statuses (for context):
{pods_json}

Pod Logs:
{logs_json}

For each pod with issues in its logs, determine:
1. Whether an anomaly or error pattern is detected
2. The severity level: "critical" for fatal errors/OOM/crashes, "warning" for recurring errors/connection issues, "info" for informational, "healthy" for no issues
3. Specific error patterns found (e.g., "Database connection refused", "OOM heap space exhausted", "Image pull failure")
4. A concise summary of what the logs reveal
5. A specific recommendation to address the log-level issues

Return your analysis as a JSON array where each element has: pod_name, namespace, error_patterns (list of strings), anomaly_detected (boolean), severity, summary, recommendation
""",
        agent=agent,
        expected_output="A JSON array of log analyses with pod_name, namespace, error_patterns, anomaly_detected, severity, summary, and recommendation fields.",
    )


def parse_log_analysis(raw_output: str) -> list[LogAnalysis]:
    try:
        text = raw_output.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0]
        data = json.loads(text)
        if isinstance(data, dict):
            data = [data]

        analyses = []
        for item in data:
            severity = Severity.HEALTHY
            s = item.get("severity", "healthy").lower()
            if s in ("critical", "warning", "info", "healthy"):
                severity = Severity(s)

            analyses.append(
                LogAnalysis(
                    pod_name=item.get("pod_name", "unknown"),
                    namespace=item.get("namespace", "default"),
                    error_patterns=item.get("error_patterns", []),
                    anomaly_detected=item.get("anomaly_detected", False),
                    severity=severity,
                    summary=item.get("summary", ""),
                    recommendation=item.get("recommendation", ""),
                    timestamp=datetime.utcnow(),
                )
            )
        return analyses
    except json.JSONDecodeError:
        return []