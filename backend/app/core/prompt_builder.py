"""
Prompt模板构建模块
"""
from typing import Dict, List, Any, Optional
from app.models.knowledge import FaultInfo, SolutionInfo
from app.models.data import SensorData


class PromptBuilder:
    """Prompt构建器"""
    
    DIAGNOSIS_PROMPT_TEMPLATE = """你是一名经验丰富的光伏设备维修专家。请基于以下信息分析用户问题，提供专业的故障诊断和维护建议。

[用户问题]
{user_query}

[相关设备知识]
{knowledge_graph_result}

[当前设备数据]
{realtime_data}

[类似历史案例]
{historical_cases}

[设备手册参考]
{manual_snippets}

请按照以下格式输出分析结果：

**根本原因分析：**
（详细分析可能的原因）

**建议维护步骤：**
1. （第一步）
2. （第二步）
...

**所需备件及库存状态：**
- （备件名称）：（库存状态）

**紧急程度：**
（高/中/低）

**注意事项：**
（如有需要补充的注意事项）

请确保回答专业、准确、可执行。"""

    KNOWLEDGE_QUERY_PROMPT_TEMPLATE = """你是一名光伏设备知识库专家。请基于以下知识图谱信息回答用户问题。

[用户问题]
{user_query}

[知识图谱查询结果]
{knowledge_result}

请用清晰、专业的方式回答用户问题。"""

    @staticmethod
    def build_diagnosis_prompt(
        user_query: str,
        knowledge_graph_result: Optional[str] = None,
        realtime_data: Optional[str] = None,
        historical_cases: Optional[str] = None,
        manual_snippets: Optional[str] = None
    ) -> str:
        """
        构建故障诊断Prompt
        
        Args:
            user_query: 用户查询
            knowledge_graph_result: 知识图谱查询结果
            realtime_data: 实时数据
            historical_cases: 历史案例
            manual_snippets: 手册片段
            
        Returns:
            构建好的Prompt
        """
        return PromptBuilder.DIAGNOSIS_PROMPT_TEMPLATE.format(
            user_query=user_query,
            knowledge_graph_result=knowledge_graph_result or "暂无相关设备知识",
            realtime_data=realtime_data or "暂无实时数据",
            historical_cases=historical_cases or "暂无历史案例",
            manual_snippets=manual_snippets or "暂无手册参考"
        )
    
    @staticmethod
    def format_knowledge_graph_result(
        faults: List[Dict[str, Any]],
        solutions: List[Dict[str, Any]],
        components: List[Dict[str, Any]]
    ) -> str:
        """
        格式化知识图谱查询结果为文本
        
        Args:
            faults: 故障列表
            solutions: 解决方案列表
            components: 部件列表
            
        Returns:
            格式化后的文本
        """
        result_parts = []
        
        if faults:
            result_parts.append("**相关故障：**")
            for fault in faults:
                result_parts.append(f"- {fault.get('description', '')}")
                if fault.get('components'):
                    result_parts.append(f"  相关部件: {', '.join(fault['components'])}")
        
        if solutions:
            result_parts.append("\n**解决方案：**")
            for solution in solutions:
                result_parts.append(f"- {solution.get('description', '')}")
                if solution.get('steps'):
                    for step in solution['steps']:
                        result_parts.append(f"  {step}")
        
        if components:
            result_parts.append("\n**相关部件：**")
            for component in components:
                result_parts.append(f"- {component.get('name', '')}")
        
        return "\n".join(result_parts) if result_parts else "未找到相关信息"
    
    @staticmethod
    def format_realtime_data(sensors: List[Dict[str, Any]]) -> str:
        """
        格式化实时数据为文本
        
        Args:
            sensors: 传感器数据列表
            
        Returns:
            格式化后的文本
        """
        if not sensors:
            return "暂无实时数据"
        
        result_parts = ["**当前传感器数据：**"]
        for sensor in sensors:
            status_text = {0: "正常", 1: "警告", 2: "报警"}.get(sensor.get('status', 0), "未知")
            unit = sensor.get('unit', '')
            value = sensor.get('value', 0)
            result_parts.append(
                f"- {sensor.get('name', '')}: {value} {unit} (状态: {status_text})"
            )
        
        return "\n".join(result_parts)
    
    @staticmethod
    def build_knowledge_query_prompt(
        user_query: str,
        knowledge_result: str
    ) -> str:
        """
        构建知识查询Prompt
        
        Args:
            user_query: 用户查询
            knowledge_result: 知识图谱查询结果
            
        Returns:
            构建好的Prompt
        """
        return PromptBuilder.KNOWLEDGE_QUERY_PROMPT_TEMPLATE.format(
            user_query=user_query,
            knowledge_result=knowledge_result
        )


# 全局实例
prompt_builder = PromptBuilder()

