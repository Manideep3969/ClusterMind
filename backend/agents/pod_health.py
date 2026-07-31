import json
from datetime import datetime
from agents.llm import analyze
from models.schemas import PodReport, Severity

logger = __import__("logging").getLogger(__name__)

SYSTEM_PROMPT = """You are a Kubernetes Pod Health Analyst. Analyze pod data and identify health issues.
You must respond with ONLY valid JSON, no markdown formatting, no code blocks, just raw JSON."""

ANALYSIS_PROMPT = """Analyze the following Kubernetes pod data and identify all health issues.

Pod Data:
{pods_json}

For each pod, determine:
1. Whether it is healthy or has issues
2. The severity level: "critical" for CrashLoopBackOff/OOMKilled, "warning" for ImagePullBackOff/high restarts, "info" for Pending, "healthy" for Running
3. Specific issues found
4. A specific, actionable recommendation to fix the issue

Return a JSON array where each element has: name, namespace, status, severity, issues (list of strings), recommendation"""


def analyze_pods(pods_data: list[dict]) -> list[PodReport]:
    if not pods_data:
        return []

    prompt = ANALYSIS_PROMPT.format(pods_json=json.dumps(pods_data, indent=2))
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
                PodReport(
                    name=item.get("name", "unknown"),
                    namespace=item.get("namespace", "default"),
                    status=item.get("status", "Unknown"),
                    restarts=item.get("restarts", 0),
                    severity=severity,
                    issues=item.get("issues", []),
                    recommendation=item.get("recommendation", ""),
                    timestamp=datetime.utcnow(),
                )
            )
        return reports
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse pod analysis: {e}")
        return []