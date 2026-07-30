from kubernetes import client, config
from kubernetes.client.exceptions import ApiException
import logging

logger = logging.getLogger(__name__)

try:
    config.load_kube_config()
except Exception:
    try:
        config.load_incluster_config()
    except Exception:
        logger.warning("Could not load Kubernetes configuration. Using mock data.")
        _USE_MOCK = True
    else:
        _USE_MOCK = False
else:
    _USE_MOCK = False


def get_core_v1():
    return client.CoreV1Api()


def get_apps_v1():
    return client.AppsV1Api()


def is_mock():
    return _USE_MOCK