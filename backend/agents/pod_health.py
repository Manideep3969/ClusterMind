import json
from datetime import datetime
from agents.llm import analyze
from models.schemas import PodReport, Severity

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

    raw = analyze(ANALYSIS_PROMPT.format(pods_json=json.dumps(pods_data, indent=2)), SYSTEM_PROMPT)

    if raw is None:
        return _rule_based_pod_analysis(pods_data)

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
        return _rule_based_pod_analysis(pods_data)


def _rule_based_pod_analysis(pods_data: list[dict]) -> list[PodReport]:
    reports = []
    for pod in pods_data:
        issues = []
        severity = Severity.HEALTHY
        recommendation = ""
        status = pod.get("status", "Unknown")
        restarts = pod.get("restarts", 0)
        name = pod.get("name", "unknown")
        namespace = pod.get("namespace", "default")

        if status == "CrashLoopBackOff":
            severity = Severity.CRITICAL
            issues.append("Container is in CrashLoopBackOff - repeatedly crashing and restarting")
            recommendation = "Check container logs with `kubectl logs` and fix the application error. Consider adding readiness/liveness probes."
        elif status == "OOMKilled":
            severity = Severity.CRITICAL
            issues.append("Container was killed due to OOM (Out of Memory)")
            recommendation = "Increase memory limits in the pod spec or optimize the application memory usage."
        elif status == "ImagePullBackOff":
            severity = Severity.WARNING
            issues.append("Cannot pull container image - ImagePullBackOff")
            recommendation = "Verify the image name and tag are correct. Check if the image registry is accessible and credentials are configured."
        elif status == "Pending":
            severity = Severity.INFO
            issues.append("Pod is in Pending state - not yet scheduled")
            recommendation = "Check if nodes have sufficient resources. Inspect with `kubectl describe pod` for scheduling failures."
        elif status == "Running":
            if restarts > 5:
                severity = Severity.WARNING
                issues.append(f"Pod has {restarts} restarts, indicating instability")
                recommendation = "Investigate restart causes with `kubectl describe pod` and check application logs."
            elif restarts > 0:
                severity = Severity.INFO
                issues.append(f"Pod has {restarts} restart(s)")
                recommendation = "Monitor for further restarts. Check logs if restarts increase."
            else:
                severity = Severity.HEALTHY
                issues.append("Pod is running normally")
                recommendation = "No action needed."

        reports.append(PodReport(
            name=name, namespace=namespace, status=status,
            restarts=restarts, severity=severity, issues=issues,
            recommendation=recommendation, timestamp=datetime.utcnow(),
        ))
    return reports