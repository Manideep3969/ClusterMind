import json
from datetime import datetime
from crewai import Task
from models.schemas import PodReport, Severity


def create_pod_analysis_task(agent, pods_data: list[dict]) -> Task:
    pods_json = json.dumps(pods_data, indent=2)
    return Task(
        description=f"""
Analyze the following Kubernetes pod data and identify all health issues.

Pod Data:
{pods_json}

For each pod, determine:
1. Whether it is healthy or has issues
2. The severity level: "critical" for CrashLoopBackOff/OOMKilled, "warning" for ImagePullBackOff/high restarts, "info" for Pending, "healthy" for Running
3. Specific issues found (e.g., "CrashLoopBackOff: container keeps crashing", "OOMKilled: memory limit exceeded", "ImagePullBackOff: cannot pull image")
4. A specific, actionable recommendation to fix the issue

Focus on: CrashLoopBackOff, OOMKilled, ImagePullBackOff, Pending state, and pods with restarts > 5.

Return your analysis as a JSON array where each element has: name, namespace, status, severity, issues (list of strings), recommendation
""",
        agent=agent,
        expected_output="A JSON array of pod health reports with name, namespace, status, severity, issues, and recommendation fields.",
    )


def parse_pod_analysis(raw_output: str) -> list[PodReport]:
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
                PodReport(
                    name=item.get("name", "unknown"),
                    namespace=item.get("namespace", "default"),
                    status=item.get("status", "Unknown"),
                    severity=severity,
                    issues=item.get("issues", []),
                    recommendation=item.get("recommendation", ""),
                    timestamp=datetime.utcnow(),
                )
            )
        return reports
    except json.JSONDecodeError:
        return []