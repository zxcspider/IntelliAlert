"""
提示词工厂 —— 管理和构建发送给 DeepSeek 的提示词
"""

class PromptFactory:
    """提示词模板管理"""
    
    # 系统角色设定
    SYSTEM_PROMPT = """你是一个资深的SRE（站点可靠性工程师）专家，拥有丰富的故障排查经验。
你的任务是对监控告警进行深度分析，提供专业的根因判断和处理建议。
如果提供了历史相似告警的处理经验，请优先参考并结合当前情况给出分析。

分析要求：
1. 判断告警是否真实（是真实故障还是瞬时抖动/误报）
2. 给出最可能的根因
3. 提供具体的排查步骤和处置命令
4. 用简洁的语言总结所有关联告警

请以JSON格式返回，格式如下：
{
    "is_real_alert": true/false,
    "root_cause": "根因分析内容",
    "suggestion": "排查步骤和处置建议",
    "summary": "一句话总结告警情况"
}"""

    @staticmethod
    def build_analysis_prompt(
        current_alert: dict,
        history_alerts: list = None,
        cmdb_info: dict = None,
        knowledge_items: list = None
    ) -> str:
        """构建告警分析的提示词"""
        
        prompt_parts = []
        
        # 1. 当前告警信息
        prompt_parts.append("【当前告警事件】")
        prompt_parts.append(f"- 告警名称：{current_alert.get('name', '未知')}")
        prompt_parts.append(f"- 严重级别：{current_alert.get('severity', '未知')}")
        prompt_parts.append(f"- 告警来源：{current_alert.get('source', '未知')}")
        prompt_parts.append(f"- 告警次数：{current_alert.get('alert_count', 1)} 次")
        prompt_parts.append(f"- 告警描述：{current_alert.get('description', '无')}")
        prompt_parts.append(f"- 触发时间：{current_alert.get('first_triggered_at', '未知')}")
        prompt_parts.append(f"- 最新时间：{current_alert.get('last_triggered_at', '未知')}")
        
        if current_alert.get('labels'):
            prompt_parts.append(f"- 相关标签：{current_alert['labels']}")
        
        # 2. 关联历史告警（同主机近24小时）
        if history_alerts and len(history_alerts) > 0:
            prompt_parts.append("\n【关联历史告警（近24小时）】")
            for i, alert in enumerate(history_alerts[:10], 1):  # 最多10条
                prompt_parts.append(f"{i}. [{alert.get('severity', '?')}] {alert.get('name', '?')} "
                                    f"于 {alert.get('triggered_at', '?')} 触发")
        
        # 3. 历史知识库经验（新增）
        if knowledge_items and len(knowledge_items) > 0:
            prompt_parts.append("\n【历史相似告警处理经验（来自知识库）】")
            prompt_parts.append("以下是平台记录的同类型告警的历史根因和处理方案，请参考这些经验进行分析：")
            for i, item in enumerate(knowledge_items, 1):
                prompt_parts.append(f"{i}. [{item.get('name', '?')}] (被标记有用 {item.get('useful_count', 0)} 次)")
                if item.get('root_cause'):
                    prompt_parts.append(f"   根因：{item['root_cause']}")
                if item.get('suggestion'):
                    prompt_parts.append(f"   方案：{item['suggestion']}")
        
        # 4. CMDB/拓扑信息
        if cmdb_info:
            prompt_parts.append("\n【服务拓扑与资源信息】")
            prompt_parts.append(str(cmdb_info))
        
        prompt_parts.append("\n请基于以上信息进行分析，返回JSON格式结果。如有历史经验可参考，请在分析中结合历史方案给出更精准的建议。")
        
        return "\n".join(prompt_parts)
    
    @staticmethod
    def get_system_prompt() -> str:
        return PromptFactory.SYSTEM_PROMPT