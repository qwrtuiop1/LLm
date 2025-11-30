"""
意图识别与实体抽取模块
"""
from typing import Dict, List, Any, Optional
from app.core.llm_service import llm_service
from app.utils.logger import logger
import json
import re


class IntentExtractor:
    """意图识别与实体抽取器"""
    
    INTENT_EXTRACTION_PROMPT = """你是一个专业的意图识别和实体抽取系统。请分析用户的问题，识别意图并提取关键实体。

用户问题：{query}

请按照以下JSON格式输出：
{{
    "intent": "故障诊断|知识查询|状态查询|其他",
    "entities": {{
        "devices": ["设备名称列表"],
        "components": ["部件名称列表"],
        "faults": ["故障现象列表"],
        "sensors": ["传感器名称列表"]
    }},
    "keywords": ["关键词列表"]
}}

只输出JSON，不要其他内容。"""

    @staticmethod
    async def extract_intent_and_entities(query: str) -> Dict[str, Any]:
        """
        提取意图和实体
        
        Args:
            query: 用户查询
            
        Returns:
            包含intent和entities的字典
        """
        try:
            prompt = IntentExtractor.INTENT_EXTRACTION_PROMPT.format(query=query)
            response = await llm_service.generate(prompt)
            
            # 尝试从响应中提取JSON
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                # 如果无法解析，使用简单规则提取
                result = IntentExtractor._fallback_extraction(query)
            
            logger.info(f"意图识别结果: {result}")
            return result
        except Exception as e:
            logger.error(f"意图识别失败: {e}")
            # 失败时使用备用方法
            return IntentExtractor._fallback_extraction(query)
    
    @staticmethod
    def _fallback_extraction(query: str) -> Dict[str, Any]:
        """
        备用提取方法（基于关键词规则）
        
        Args:
            query: 用户查询
            
        Returns:
            提取结果
        """
        # 设备关键词
        device_keywords = ["印刷机", "PECVD", "烧结炉", "丝印", "DEK", "Centrotherm"]
        # 故障关键词
        fault_keywords = ["故障", "问题", "异常", "错误", "报警", "告警", "不工作", "坏了"]
        # 部件关键词
        component_keywords = ["导轨", "编码器", "真空泵", "阀门", "传感器", "电机"]
        # 传感器关键词
        sensor_keywords = ["温度", "压力", "真空度", "电流", "电压", "位置"]
        
        devices = [kw for kw in device_keywords if kw in query]
        faults = [kw for kw in fault_keywords if kw in query]
        components = [kw for kw in component_keywords if kw in query]
        sensors = [kw for kw in sensor_keywords if kw in query]
        
        # 判断意图
        if faults or any(kw in query for kw in ["原因", "怎么办", "如何解决"]):
            intent = "故障诊断"
        elif any(kw in query for kw in ["查询", "查看", "状态", "数据"]):
            intent = "状态查询"
        elif any(kw in query for kw in ["知识", "了解", "是什么"]):
            intent = "知识查询"
        else:
            intent = "其他"
        
        return {
            "intent": intent,
            "entities": {
                "devices": devices,
                "components": components,
                "faults": faults,
                "sensors": sensors
            },
            "keywords": list(set(devices + faults + components + sensors))
        }


# 全局实例
intent_extractor = IntentExtractor()

