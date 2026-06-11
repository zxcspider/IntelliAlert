from sqlalchemy import String, Boolean, Integer
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class NotificationConfig(Base):
    __tablename__ = "notification_config"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    channel: Mapped[str] = mapped_column(String(50), default="dingtalk")
    webhook_url: Mapped[str] = mapped_column(String(500), default="")
    enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    severity_filter: Mapped[str] = mapped_column(String(100), default="")

    def to_dict(self):
        return {
            "id": self.id,
            "channel": self.channel,
            "webhook_url": self.webhook_url,
            "enabled": self.enabled,
            "severity_filter": self.severity_filter,
        }