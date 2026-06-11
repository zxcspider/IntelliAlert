from sqlalchemy import String, Text, DateTime, JSON, Integer
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from datetime import datetime, timezone


class KnowledgeItem(Base):
    __tablename__ = "knowledge_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)  # 告警名称
    root_cause: Mapped[str] = mapped_column(Text, default="")
    suggestion: Mapped[str] = mapped_column(Text, default="")
    summary: Mapped[str] = mapped_column(Text, default="")
    labels: Mapped[dict] = mapped_column(JSON, default=dict)  # 原始标签
    source_event_id: Mapped[int] = mapped_column(Integer, nullable=True)
    source_analysis_id: Mapped[int] = mapped_column(Integer, nullable=True)
    useful_count: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "root_cause": self.root_cause,
            "suggestion": self.suggestion,
            "summary": self.summary,
            "labels": self.labels,
            "source_event_id": self.source_event_id,
            "source_analysis_id": self.source_analysis_id,
            "useful_count": self.useful_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }