"""
响应解析与格式化模块
"""
from typing import Dict, List, Any, Optional
import re
from app.models.chat import SourceInfo, ChatResponse
from app.utils.logger import logger


class ResponseParser:
    """响应解析器"""
    
    @staticmethod
    def parse_llm_response(
        response: str,
        sources: List[SourceInfo],
        session_id: str
    ) -> ChatResponse:
        """
        解析LLM响应并构建ChatResponse
        
        Args:
            response: LLM原始响应
            sources: 信息来源列表
            session_id: 会话ID
            
        Returns:
            ChatResponse对象
        """
        # 提取建议操作
        suggested_actions = ResponseParser._extract_suggested_actions(response)
        
        # 计算置信度（基于来源数量和质量）
        confidence = ResponseParser._calculate_confidence(sources, response)
        
        return ChatResponse(
            answer=response,
            sources=sources,
            confidence=confidence,
            suggested_actions=suggested_actions,
            session_id=session_id
        )
    
    @staticmethod
    def _extract_suggested_actions(response: str) -> List[str]:
        """
        从响应中提取建议操作
        
        Args:
            response: LLM响应文本
            
        Returns:
            建议操作列表
        """
        actions = []
        
        # 查找"建议维护步骤"部分
        steps_match = re.search(
            r'建议维护步骤[：:]\s*\n((?:\d+\.\s*[^\n]+\n?)+)',
            response,
            re.MULTILINE
        )
        
        if steps_match:
            steps_text = steps_match.group(1)
            # 提取每个步骤
            step_pattern = r'\d+\.\s*([^\n]+)'
            steps = re.findall(step_pattern, steps_text)
            actions.extend([step.strip() for step in steps])
        
        return actions if actions else []
    
    @staticmethod
    def _calculate_confidence(
        sources: List[SourceInfo],
        response: str
    ) -> float:
        """
        计算响应置信度
        
        Args:
            sources: 信息来源列表
            response: LLM响应文本
            
        Returns:
            置信度（0-1）
        """
        base_confidence = 0.5
        
        # 基于来源数量
        if len(sources) > 0:
            base_confidence += min(len(sources) * 0.1, 0.3)
        
        # 基于来源类型
        source_types = [s.type for s in sources]
        if "knowledge_graph" in source_types:
            base_confidence += 0.1
        if "realtime_data" in source_types:
            base_confidence += 0.1
        
        # 基于响应长度（太短可能不完整）
        if len(response) < 50:
            base_confidence -= 0.2
        
        return max(0.0, min(1.0, base_confidence))
    
    @staticmethod
    def extract_emergency_level(response: str) -> str:
        """
        从响应中提取紧急程度
        
        Args:
            response: LLM响应文本
            
        Returns:
            紧急程度（高/中/低）
        """
        emergency_match = re.search(
            r'紧急程度[：:]\s*(高|中|低)',
            response
        )
        
        if emergency_match:
            return emergency_match.group(1)
        
        return "中"  # 默认值


# 全局实例
response_parser = ResponseParser()

