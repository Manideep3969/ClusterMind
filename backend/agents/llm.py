import json
import logging
from config import OPENAI_API_KEY, OPENAI_BASE_URL, LLM_MODEL

logger = logging.getLogger(__name__)

_client = None


def _get_openai_client():
    from openai import OpenAI
    return OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)


def _get_zhipuai_client():
    from zhipuai import ZhipuAI
    return ZhipuAI(api_key=OPENAI_API_KEY)


def analyze(prompt: str, system: str = "You are a Kubernetes expert SRE assistant. You must respond with ONLY valid JSON, no markdown formatting, no code blocks, just raw JSON.") -> str:
    if not OPENAI_API_KEY:
        logger.warning("No API key configured")
        return None

    providers = [
        ("OpenAI-compatible", _call_openai),
        ("ZhipuAI", _call_zhipuai),
    ]

    for name, call_fn in providers:
        try:
            result = call_fn(prompt, system)
            if result:
                logger.info(f"LLM analysis succeeded via {name}")
                return result
        except Exception as e:
            logger.warning(f"{name} failed: {e}")
            continue

    logger.warning("All LLM providers failed")
    return None


def _call_openai(prompt: str, system: str) -> str | None:
    global _client
    if _client is None:
        _client = _get_openai_client()
    response = _client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
    )
    return response.choices[0].message.content


def _call_zhipuai(prompt: str, system: str) -> str | None:
    client = _get_zhipuai_client()
    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
    )
    return response.choices[0].message.content


def _rule_based_analysis(prompt: str) -> str:
    if "pod" in prompt.lower() and "health" in prompt.lower():
        return json.dumps([
            {"name": "pod-analysis", "namespace": "default", "status": "Unknown",
             "severity": "warning", "issues": ["Rule-based analysis: LLM unavailable"],
             "recommendation": "Configure OPENAI_API_KEY in .env for AI-powered analysis"}
        ])
    elif "node" in prompt.lower() and "health" in prompt.lower():
        return json.dumps([
            {"name": "node-analysis", "status": "Unknown", "severity": "warning",
             "conditions": [], "cpu_usage_percent": None, "memory_usage_percent": None,
             "issues": ["Rule-based analysis: LLM unavailable"],
             "recommendation": "Configure OPENAI_API_KEY in .env for AI-powered analysis"}
        ])
    elif "log" in prompt.lower():
        return json.dumps([
            {"pod_name": "log-analysis", "namespace": "default", "error_patterns": [],
             "anomaly_detected": False, "severity": "warning",
             "summary": "Rule-based analysis: LLM unavailable",
             "recommendation": "Configure OPENAI_API_KEY in .env for AI-powered analysis"}
        ])
    elif "cluster" in prompt.lower() or "orchestrat" in prompt.lower():
        return json.dumps({
            "overall_severity": "warning", "summary": "LLM unavailable - using rule-based analysis",
            "recommendations": ["Configure OPENAI_API_KEY in .env for AI-powered analysis"],
            "healthy_pods": 0, "unhealthy_pods": 0,
            "healthy_nodes": 0, "unhealthy_nodes": 0
        })
    return None