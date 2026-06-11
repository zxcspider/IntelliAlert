from datetime import datetime, timezone
from sqlalchemy import select
from app.core.database import async_session
from app.models.silence_rule import SilenceRule
from app.models.alert import StandardAlert


class SilenceEngine:
    async def is_silenced(self, alert: StandardAlert) -> bool:
        """检查告警是否被某个启用的静默规则匹配"""
        async with async_session() as session:
            now = datetime.now(timezone.utc)
            stmt = select(SilenceRule).where(
                SilenceRule.enabled == True,
                SilenceRule.starts_at <= now,
                SilenceRule.ends_at >= now
            )
            result = await session.execute(stmt)
            rules = result.scalars().all()

            for rule in rules:
                if self._match_rule(rule, alert):
                    return True
        return False

    def _match_rule(self, rule: SilenceRule, alert: StandardAlert) -> bool:
        """检查单个规则是否匹配告警"""
        matchers = rule.matchers  # dict
        if not matchers:
            return False

        # 所有条件必须同时满足（AND 逻辑）
        for key, value in matchers.items():
            # 优先检查告警的 labels
            if key in alert.labels:
                if alert.labels[key] != value:
                    return False
            # 也检查告警自身属性（如 severity, source, name）
            elif hasattr(alert, key):
                if getattr(alert, key) != value:
                    return False
            else:
                return False  # 条件中指定的键在告警中不存在
        return True


silence_engine = SilenceEngine()