"""
AI 分析引擎 —— 调用 DeepSeek API 进行告警分析
"""
from openai import OpenAI
from app.core.config import settings
from app.services.prompt_factory import PromptFactory
from app.services.context_collector import ContextCollector
from app.models.event import AlertEvent
from app.models.analysis import AIAnalysisResult
from app.core.database import async_session
from sqlalchemy import select
import json
import re


class AIAnalyzer:
    """AI 告警分析器"""
    
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_base_url
        )
        self.model = settings.deepseek_model
        self.collector = ContextCollector()
    
    async def analyze_event(self, event: AlertEvent) -> AIAnalysisResult:
        """
        分析一个告警事件
        
        流程：
        1. 收集上下文（历史告警、CMDB信息）
        2. 构建提示词
        3. 调用 DeepSeek API
        4. 解析结果
        5. 存储到数据库
        """
        
        # 1. 收集上下文
        context = await self.collector.collect(event)
        
        # 2. 构建当前告警信息
        current_alert = {
            "name": event.name,
            "severity": event.severity,
            "source": event.source,
            "alert_count": event.alert_count,
            "description": event.description,
            "first_triggered_at": event.first_triggered_at.isoformat() if event.first_triggered_at else "",
            "last_triggered_at": event.last_triggered_at.isoformat() if event.last_triggered_at else "",
            "labels": event.labels,
        }
        
        # 3. 构建提示词
        user_prompt = PromptFactory.build_analysis_prompt(
            current_alert=current_alert,
            history_alerts=context.get("history_alerts", []),
            cmdb_info=context.get("cmdb_info", {}),
        )
        
        # 4. 调用 DeepSeek
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": PromptFactory.get_system_prompt()},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                max_tokens=2000,
            )
            
            raw_content = response.choices[0].message.content
            tokens = response.usage.total_tokens
            
        except Exception as e:
            raw_content = json.dumps({
                "is_real_alert": True,
                "root_cause": f"AI分析调用失败: {str(e)}",
                "suggestion": "请人工排查",
                "summary": "AI分析服务异常"
            })
            tokens = 0
        
        # 5. 解析结果
        parsed = self._parse_response(raw_content)
        
        # 6. 存储到数据库
        analysis = await self._save_result(
            event_id=event.id,
            parsed=parsed,
            raw_response={"raw": raw_content},
            context_used=context,
            model_used=self.model,
            tokens_used=tokens,
        )
        
        return analysis
    
    def _parse_response(self, raw: str) -> dict:
        """解析 DeepSeek 返回的 JSON"""
        try:
            # 尝试提取 JSON
            json_match = re.search(r'\{.*\}', raw, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            return json.loads(raw)
        except json.JSONDecodeError:
            return {
                "is_real_alert": True,
                "root_cause": raw[:500],
                "suggestion": "请人工查看分析结果",
                "summary": raw[:200],
            }
    
    async def _save_result(
        self,
        event_id: int,
        parsed: dict,
        raw_response: dict,
        context_used: dict,
        model_used: str,
        tokens_used: int,
    ) -> AIAnalysisResult:
        """存储分析结果到数据库"""
        async with async_session() as session:
            analysis = AIAnalysisResult(
                event_id=event_id,
                root_cause=parsed.get("root_cause", ""),
                suggestion=parsed.get("suggestion", ""),
                summary=parsed.get("summary", ""),
                is_real_alert=parsed.get("is_real_alert", True),
                raw_response=raw_response,
                context_used=context_used,
                model_used=model_used,
                tokens_used=tokens_used,
            )
            session.add(analysis)
            await session.commit()
            await session.refresh(analysis)
            return analysis