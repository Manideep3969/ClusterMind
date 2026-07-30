from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class Severity(str, Enum):
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"
    HEALTHY = "healthy"


class PodStatus(str, Enum):
    RUNNING = "Running"
    PENDING = "Pending"
    FAILED = "Failed"
    CRASH_LOOP_BACK_OFF = "CrashLoopBackOff"
    OOM_KILLED = "OOMKilled"
    IMAGE_PULL_BACK_OFF = "ImagePullBackOff"
    COMPLETED = "Completed"
    UNKNOWN = "Unknown"


class NodeCondition(str, Enum):
    READY = "Ready"
    MEMORY_PRESSURE = "MemoryPressure"
    DISK_PRESSURE = "DiskPressure"
    PID_PRESSURE = "PIDPressure"
    NETWORK_UNAVAILABLE = "NetworkUnavailable"


class PodReport(BaseModel):
    name: str = Field(..., description="Pod name")
    namespace: str = Field(..., description="Namespace")
    status: str = Field(default="Unknown")
    restarts: int = Field(default=0)
    severity: Severity = Field(default=Severity.HEALTHY)
    issues: list[str] = Field(default_factory=list)
    recommendation: str = Field(default="")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class NodeReport(BaseModel):
    name: str = Field(..., description="Node name")
    status: str = Field(default="Unknown")
    conditions: list[str] = Field(default_factory=list)
    cpu_usage_percent: Optional[float] = None
    memory_usage_percent: Optional[float] = None
    severity: Severity = Field(default=Severity.HEALTHY)
    issues: list[str] = Field(default_factory=list)
    recommendation: str = Field(default="")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class LogAnalysis(BaseModel):
    pod_name: str = Field(..., description="Pod name")
    namespace: str = Field(..., description="Namespace")
    error_patterns: list[str] = Field(default_factory=list)
    anomaly_detected: bool = Field(default=False)
    severity: Severity = Field(default=Severity.HEALTHY)
    summary: str = Field(default="")
    recommendation: str = Field(default="")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ClusterHealthReport(BaseModel):
    cluster_name: str = Field(default="kind-cluster")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    overall_severity: Severity = Field(default=Severity.HEALTHY)
    pod_reports: list[PodReport] = Field(default_factory=list)
    node_reports: list[NodeReport] = Field(default_factory=list)
    log_analyses: list[LogAnalysis] = Field(default_factory=list)
    summary: str = Field(default="")
    recommendations: list[str] = Field(default_factory=list)
    healthy_pods: int = Field(default=0)
    unhealthy_pods: int = Field(default=0)
    healthy_nodes: int = Field(default=0)
    unhealthy_nodes: int = Field(default=0)