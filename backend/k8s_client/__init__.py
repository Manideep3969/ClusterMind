from kubernetes import client, config
from kubernetes.client.exceptions import ApiException
import logging

logger = logging.getLogger(__name__)

_USE_MOCK = False
_K8S_AVAILABLE = False

try:
    config.load_kube_config()
    v1 = client.CoreV1Api()
    v1.list_namespace(limit=1)
    _K8S_AVAILABLE = True
except config.config_exception.ConfigException:
    try:
        config.load_incluster_config()
        v1 = client.CoreV1Api()
        v1.list_namespace(limit=1)
        _K8S_AVAILABLE = True
    except Exception:
        logger.warning("Could not load Kubernetes configuration. Using mock data.")
        _USE_MOCK = True
except Exception as e:
    logger.warning(f"Kubernetes API not reachable ({e}). Using mock data.")
    _USE_MOCK = True


def get_core_v1():
    return client.CoreV1Api()


def get_apps_v1():
    return client.AppsV1Api()


def is_mock():
    return _USE_MOCK