import json
from datetime import datetime
from agents.llm import analyze
from models.schemas import LogAnalysis, Severity

logger = __import__("logging").getLogger(__name__)

SYSTEM_PROMPT = """You are a Kubernetes Log and Metric Analyzer. Detect error patterns and anomalies in pod logs.
You must respond with ONLY valid JSON, no markdown formatting, no code blocks, just raw JSON."""

ANALYSIS_PROMPT = """Analyze the following Kubernetes pod logs and statuses to detect error patterns and anomalies.

Pod Statuses (for context):
{pods_json}

Pod Logs:
{logs_json}

For each pod with issues in its logs, determine:
1. Whether an anomaly or error pattern is detected
2. The severity level: "critical" for fatal/OOM/crashes, "warning" for recurring errors, "healthy" for no issues
3. Specific error patterns found
4. A concise summary of what the logs reveal
5. A recommendation to address the issues

Return a JSON array where each element has: pod_name, namespace, error_patterns (list of strings), anomaly_detected (boolean), severity, summary, recommendation"""


def analyze_logs(pods_data: list[dict], logs_data: dict[str, str]) -> list[LogAnalysis]:
    if not logs_data:
        return []

    prompt = ANALYSIS_PROMPT.format(
        pods_json=json.dumps(pods_data, indent=2),
        logs_json=json.dumps({k: v[:2000] for k, v in logs_data.items()}, indent=2),
    )
    raw = analyze(prompt, SYSTEM_PROMPT)

    try:
        text = raw.strip()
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
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse log analysis: {e}")
        return []