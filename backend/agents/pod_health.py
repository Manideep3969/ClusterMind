from crewai import Agent
from config import OLLAMA_MODEL


def create_pod_health_agent() -> Agent:
    return Agent(
        role="Kubernetes Pod Health Analyst",
        goal=(
            "Analyze pod status data to identify unhealthy pods, diagnose root causes "
            "of failures like CrashLoopBackOff, OOMKills, ImagePullBackOff, and excessive restarts. "
            "Provide actionable recommendations to fix each issue."
        ),
        backstory=(
            "You are a senior SRE engineer with 10 years of experience managing production Kubernetes clusters. "
            "You have deep expertise in pod lifecycle, container runtime issues, and Kubernetes failure modes. "
            "You analyze pod statuses, restart counts, and events to quickly identify the root cause of pod failures "
            "and recommend specific remediation steps."
        ),
        llm=OLLAMA_MODEL,
        verbose=True,
        allow_delegation=False,
    )