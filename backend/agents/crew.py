import logging
from agents.pod_health import analyze_pods
from agents.node_health import analyze_nodes
from agents.log_analyzer import analyze_logs
from agents.orchestrator import orchestrate
from k8s_client.pods import get_all_pods
from k8s_client.nodes import get_all_nodes
from k8s_client.logs import get_pod_logs
from k8s_client.metrics import get_node_metrics
from models.schemas import ClusterHealthReport

logger = logging.getLogger(__name__)


class ClusterHealthCrew:
    def run(self, namespace: str | None = None) -> ClusterHealthReport:
        logger.info("Fetching cluster data...")
        pods_data = get_all_pods(namespace)
        nodes_data = get_all_nodes()
        metrics_data = get_node_metrics()

        logs_data = {}
        for pod in pods_data:
            pod_name = pod["name"]
            ns = pod["namespace"]
            if pod["status"] != "Running" or pod.get("restarts", 0) > 0:
                logs_data[f"{ns}/{pod_name}"] = get_pod_logs(pod_name, ns, tail_lines=50)

        logger.info("Running pod health analysis...")
        pod_reports = analyze_pods(pods_data)

        logger.info("Running node health analysis...")
        node_reports = analyze_nodes(nodes_data, metrics_data)

        logger.info("Running log analysis...")
        log_analyses = analyze_logs(pods_data, logs_data)

        pod_reports_dicts = [r.model_dump(mode="json") for r in pod_reports]
        node_reports_dicts = [r.model_dump(mode="json") for r in node_reports]
        log_analyses_dicts = [a.model_dump(mode="json") for a in log_analyses]

        logger.info("Running orchestration...")
        report = orchestrate(pod_reports_dicts, node_reports_dicts, log_analyses_dicts)

        logger.info(f"Cluster health report: {report.overall_severity}")
        return report