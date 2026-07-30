import logging
from crewai import Crew, Process
from agents.pod_health import create_pod_health_agent
from agents.node_health import create_node_health_agent
from agents.log_analyzer import create_log_analyzer_agent
from agents.orchestrator import create_orchestrator_agent
from agents.pod_tasks import create_pod_analysis_task, parse_pod_analysis
from agents.node_tasks import create_node_analysis_task, parse_node_analysis
from agents.log_tasks import create_log_analysis_task, parse_log_analysis
from agents.orchestrator_tasks import create_orchestration_task, parse_orchestration
from k8s_client.pods import get_all_pods
from k8s_client.nodes import get_all_nodes
from k8s_client.logs import get_pod_logs
from k8s_client.metrics import get_node_metrics
from models.schemas import ClusterHealthReport

logger = logging.getLogger(__name__)


class ClusterHealthCrew:
    def __init__(self):
        self.pod_agent = create_pod_health_agent()
        self.node_agent = create_node_health_agent()
        self.log_agent = create_log_analyzer_agent()
        self.orchestrator = create_orchestrator_agent()

    def run(self, namespace: str | None = None) -> ClusterHealthReport:
        pods_data = get_all_pods(namespace)
        nodes_data = get_all_nodes()
        metrics_data = get_node_metrics()

        logs_data = {}
        for pod in pods_data:
            pod_name = pod["name"]
            ns = pod["namespace"]
            if pod["status"] != "Running" or pod["restarts"] > 0:
                logs_data[f"{ns}/{pod_name}"] = get_pod_logs(pod_name, ns, tail_lines=50)

        pod_task = create_pod_analysis_task(self.pod_agent, pods_data)
        node_task = create_node_analysis_task(self.node_agent, nodes_data, metrics_data)
        log_task = create_log_analysis_task(self.log_agent, pods_data, logs_data)

        crew = Crew(
            agents=[self.pod_agent, self.node_agent, self.log_agent],
            tasks=[pod_task, node_task, log_task],
            process=Process.SEQUENTIAL,
            verbose=True,
        )

        logger.info("Starting crew analysis...")
        result = crew.kickoff()

        pod_reports = parse_pod_analysis(pod_task.output.raw if hasattr(pod_task, 'output') else str(result))
        node_reports = parse_node_analysis(node_task.output.raw if hasattr(node_task, 'output') else str(result))
        log_analyses = parse_log_analysis(log_task.output.raw if hasattr(log_task, 'output') else str(result))

        pod_reports_dicts = [r.model_dump(mode="json") for r in pod_reports]
        node_reports_dicts = [r.model_dump(mode="json") for r in node_reports]
        log_analyses_dicts = [a.model_dump(mode="json") for a in log_analyses]

        orch_task = create_orchestration_task(
            self.orchestrator, pod_reports_dicts, node_reports_dicts, log_analyses_dicts
        )

        orch_crew = Crew(
            agents=[self.orchestrator],
            tasks=[orch_task],
            process=Process.SEQUENTIAL,
            verbose=True,
        )

        logger.info("Starting orchestrator synthesis...")
        orch_result = orch_crew.kickoff()

        report = parse_orchestration(
            orch_task.output.raw if hasattr(orch_task, 'output') else str(orch_result),
            pod_reports,
            node_reports,
            log_analyses,
        )

        logger.info(f"Cluster health report: {report.overall_severity}")
        return report