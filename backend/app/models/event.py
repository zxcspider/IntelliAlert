from sqlalchemy import Column, String, Integer, DateTime, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from datetime import datetime, timezone
import enum


class EventStatus(str, enum.Enum):
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    SILENCED = "silenced"  # ========== 新增 ==========


class AlertEvent(Base):
    __tablename__ = "alert_events"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    fingerprint: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255))
    source: Mapped[str] = mapped_column(String(50))
    severity: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(20), default=EventStatus.ACTIVE)
    description: Mapped[str] = mapped_column(Text, default="")
    alert_count: Mapped[int] = mapped_column(Integer, default=1)
    first_alert_id: Mapped[str] = mapped_column(String(255), default="")
    last_alert_id: Mapped[str] = mapped_column(String(255), default="")
    labels: Mapped[dict] = mapped_column(JSON, default=dict)
    # AI 分析状态
    ai_analysis_status: Mapped[str] = mapped_column(String(20), default="pending", server_default="pending")
    
    # ========== 新增：确认/处置字段 ==========
    acknowledged_by: Mapped[str] = mapped_column(String(100), nullable=True)
    acknowledged_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_by: Mapped[str] = mapped_column(String(100), nullable=True)
    resolved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # 修复：加上 timezone=True
    first_triggered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_triggered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    def to_dict(self):
        return {
            "id": self.id,
            "fingerprint": self.fingerprint,
            "name": self.name,
            "source": self.source,
            "severity": self.severity,
            "status": self.status,
            "description": self.description,
            "alert_count": self.alert_count,
            "first_alert_id": self.first_alert_id,
            "last_alert_id": self.last_alert_id,
            "labels": self.labels,
            "first_triggered_at": self.first_triggered_at.isoformat() if self.first_triggered_at else None,
            "last_triggered_at": self.last_triggered_at.isoformat() if self.last_triggered_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "ai_analysis_status": self.ai_analysis_status,
            # ========== 新增 ==========
            "acknowledged_by": self.acknowledged_by,
            "acknowledged_at": self.acknowledged_at.isoformat() if self.acknowledged_at else None,
            "resolved_by": self.resolved_by,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
        }