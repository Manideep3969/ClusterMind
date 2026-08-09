import json
from datetime import datetime
from agents.llm import analyze
from models.schemas import LogAnalysis, Severity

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

    if raw is None:
        return _rule_based_log_analysis(logs_data)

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
    except json.JSONDecodeError:
        return _rule_based_log_analysis(logs_data)


def _rule_based_log_analysis(logs_data: dict[str, str]) -> list[LogAnalysis]:
    analyses = []
    for key, logs in logs_data.items():
        parts = key.split("/", 1)
        namespace = parts[0] if len(parts) > 1 else "default"
        pod_name = parts[1] if len(parts) > 1 else key

        error_patterns = []
        severity = Severity.HEALTHY
        summary = "No significant issues detected in logs"
        recommendation = "No action needed."
        anomaly_detected = False

        logs_lower = logs.lower()

        if "oom" in logs_lower or "out of memory" in logs_lower or "heap" in logs_lower and "exhausted" in logs_lower:
            severity = Severity.CRITICAL
            error_patterns.append("OOM/Heap exhaustion detected")
            summary = f"Pod {pod_name} experienced OOM or heap exhaustion"
            recommendation = "Increase memory limits or optimize application memory usage."
            anomaly_detected = True
        elif "connection refused" in logs_lower or "connection timed out" in logs_lower:
            severity = Severity.WARNING
            error_patterns.append("Database/service connection failures")
            summary = f"Pod {pod_name} has connection failures to dependencies"
            recommendation = "Check service endpoints and network connectivity. Verify the dependent service is running."
            anomaly_detected = True
        elif "image" in logs_lower and ("pull" in logs_lower or "not found" in logs_lower or "back-off" in logs_lower):
            severity = Severity.WARNING
            error_patterns.append("Image pull failure")
            summary = f"Pod {pod_name} cannot pull its container image"
            recommendation = "Verify image name/tag and check registry access and credentials."
            anomaly_detected = True
        elif "error" in logs_lower or "fatal" in logs_lower or "panic" in logs_lower:
            severity = Severity.WARNING
            error_count = logs_lower.count("error") + logs_lower.count("fatal")
            error_patterns.append(f"Application errors detected ({error_count} occurrences)")
            summary = f"Pod {pod_name} has application-level errors"
            recommendation = "Review application logs for specific error messages and fix accordingly."
            anomaly_detected = True

        analyses.append(LogAnalysis(
            pod_name=pod_name, namespace=namespace,
            error_patterns=error_patterns, anomaly_detected=anomaly_detected,
            severity=severity, summary=summary,
            recommendation=recommendation, timestamp=datetime.utcnow(),
        ))
    return analyses