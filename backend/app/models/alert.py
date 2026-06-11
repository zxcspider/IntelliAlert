from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from enum import Enum
import hashlib
import json


class AlertSeverity(str, Enum):
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"


class AlertStatus(str, Enum):
    FIRING = "firing"
    RESOLVED = "resolved"


class StandardAlert(BaseModel):
    alert_id: str
    fingerprint: str = ""
    source: str
    name: str
    severity: AlertSeverity
    status: AlertStatus
    description: str = ""
    summary: str = ""
    value: Optional[float] = None
    metric: Optional[str] = None
    labels: dict = Field(default_factory=dict)
    annotations: dict = Field(default_factory=dict)
    triggered_at: datetime
    received_at: datetime = Field(default_factory=datetime.utcnow)

    def generate_fingerprint(self) -> str:
        fingerprint_labels = {k: v for k, v in self.labels.items()
                              if k not in ['value', '__value__', 'time', 'timestamp']}
        fingerprint_string = json.dumps({
            'name': self.name,
            'labels': fingerprint_labels,
            'source': self.source
        }, sort_keys=True)
        return hashlib.md5(fingerprint_string.encode()).hexdigest()

    @field_validator('fingerprint')
    @classmethod
    def set_fingerprint(cls, v, info):
        if not v and 'name' in info.data and 'labels' in info.data:
            temp = cls(**info.data)
            return temp.generate_fingerprint()
        return v


class PrometheusAlertMessage(BaseModel):
    version: str = "4"
    groupKey: str = ""
    truncatedAlerts: int = 0
    status: str = "firing"
    receiver: str = ""
    groupLabels: dict = Field(default_factory=dict)
    commonLabels: dict = Field(default_factory=dict)
    commonAnnotations: dict = Field(default_factory=dict)
    externalURL: str = ""
    alerts: list = Field(default_factory=list)