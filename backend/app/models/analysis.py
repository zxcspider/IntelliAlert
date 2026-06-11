from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from datetime import datetime, timezone


class AIAnalysisResult(Base):
    """AI 分析结果"""
    __tablename__ = "ai_analysis_results"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    
    # 关联的告警事件
    event_id: Mapped[int] = mapped_column(Integer, ForeignKey("alert_events.id"), nullable=False, index=True)
    
    # 分析结果
    root_cause: Mapped[str] = mapped_column(Text, default="")        # 根因分析
    suggestion: Mapped[str] = mapped_column(Text, default="")        # 处理建议
    summary: Mapped[str] = mapped_column(Text, default="")           # 告警总结
    is_real_alert: Mapped[bool] = mapped_column(Boolean, default=True) # 是否真实告警
    
    # 原始响应（完整保留 DeepSeek 返回）
    raw_response: Mapped[dict] = mapped_column(JSON, default=dict)
    
    # 使用的上下文信息（用于调试）
    context_used: Mapped[dict] = mapped_column(JSON, default=dict)
    
    # 反馈
    useful: Mapped[bool] = mapped_column(Boolean, nullable=True)
    user_feedback: Mapped[str] = mapped_column(Text, nullable=True)
    
    # 模型信息
    model_used: Mapped[str] = mapped_column(String(100), default="")
    tokens_used: Mapped[int] = mapped_column(Integer, default=0)
    
    # 时间
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    def to_dict(self):
        return {
            "id": self.id,
            "event_id": self.event_id,
            "root_cause": self.root_cause,
            "suggestion": self.suggestion,
            "summary": self.summary,
            "is_real_alert": self.is_real_alert,
            "model_used": self.model_used,
            "tokens_used": self.tokens_used,
            "useful": self.useful,
            "user_feedback": self.user_feedback,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }