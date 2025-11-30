"""
智能体协调器（核心业务流程控制）
"""
from typing import Dict, List, Any, Optional
import uuid
from datetime import datetime

from app.core.intent_extractor import intent_extractor
from app.core.llm_service import llm_service
from app.core.prompt_builder import prompt_builder
from app.core.response_parser import response_parser
from app.services.neo4j_service import neo4j_service
from app.services.influxdb_service import influxdb_service
from app.models.chat import ChatRequest, ChatResponse, SourceInfo
from app.utils.logger import logger
from app.utils.exceptions import PVDiagnosisException


class Orchestrator:
    """智能体协调器"""
    
    def __init__(self):
        self._initialized = False
    
    async def initialize(self):
        """初始化服务连接"""
        if self._initialized:
            return
        
        try:
            # 初始化LLM服务（允许失败，使用mock模式）
            try:
                await llm_service.load_model()
            except Exception as e:
                logger.warning(f"LLM服务初始化失败，将使用模拟模式: {e}")
            
            # 初始化Neo4j连接（允许失败，开发模式）
            try:
                await neo4j_service.connect()
            except Exception as e:
                logger.warning(f"Neo4j连接失败（开发模式，服务仍可启动）: {e}")
                logger.warning("提示: 如需使用知识图谱功能，请启动Neo4j服务: docker-compose up -d neo4j")
            
            # 初始化InfluxDB连接（允许失败，开发模式）
            try:
                influxdb_service.connect()
            except Exception as e:
                logger.warning(f"InfluxDB连接失败（开发模式，服务仍可启动）: {e}")
                logger.warning("提示: 如需使用时序数据功能，请启动InfluxDB服务: docker-compose up -d influxdb")
            
            self._initialized = True
            logger.info("Orchestrator初始化完成（部分服务可能未连接，这是正常的开发模式）")
        except Exception as e:
            logger.error(f"Orchestrator初始化失败: {e}")
            # 不再抛出异常，允许服务启动（开发模式）
            logger.warning("服务将在降级模式下启动，部分功能可能不可用")
            self._initialized = True
    
    async def process_query(
        self,
        request: ChatRequest
    ) -> ChatResponse:
        """
        处理用户查询（核心流程）
        
        Args:
            request: 聊天请求
            
        Returns:
            聊天响应
        """
        if not self._initialized:
            await self.initialize()
        
        # 生成或使用会话ID
        session_id = request.session_id or str(uuid.uuid4())
        
        try:
            # 步骤1: 意图识别与实体抽取
            logger.info(f"开始处理查询: {request.query[:50]}...")
            intent_result = await intent_extractor.extract_intent_and_entities(request.query)
            
            # 步骤2: 并行查询多源信息
            knowledge_result = None
            realtime_data = None
            historical_cases = None
            
            # 查询知识图谱
            if neo4j_service._connected and (intent_result.get("entities", {}).get("devices") or intent_result.get("entities", {}).get("components")):
                try:
                    entities = (
                        intent_result.get("entities", {}).get("devices", []) +
                        intent_result.get("entities", {}).get("components", []) +
                        intent_result.get("entities", {}).get("faults", [])
                    )
                    if entities:
                        knowledge_result = await neo4j_service.query_faults_by_entities(entities)
                except Exception as e:
                    logger.warning(f"知识图谱查询失败: {e}")
            
            # 查询实时数据（如果有设备ID）
            if influxdb_service._connected and intent_result.get("entities", {}).get("devices"):
                try:
                    device_id = intent_result["entities"]["devices"][0]  # 使用第一个设备
                    sensors = intent_result.get("entities", {}).get("sensors")
                    realtime_data = influxdb_service.get_realtime_data(
                        device_id,
                        sensors if sensors else None
                    )
                except Exception as e:
                    logger.warning(f"实时数据查询失败: {e}")
            
            # 步骤3: 构建增强Prompt
            knowledge_text = prompt_builder.format_knowledge_graph_result(
                knowledge_result or [],
                [],
                []
            ) if knowledge_result else None
            
            realtime_text = prompt_builder.format_realtime_data(
                realtime_data or []
            ) if realtime_data else None
            
            prompt = prompt_builder.build_diagnosis_prompt(
                user_query=request.query,
                knowledge_graph_result=knowledge_text,
                realtime_data=realtime_text,
                historical_cases=historical_cases,
                manual_snippets=None
            )
            
            # 步骤4: LLM推理生成
            llm_response = await llm_service.generate(prompt)
            
            # 步骤5: 构建来源信息
            sources = []
            if knowledge_result:
                sources.append(SourceInfo(
                    type="knowledge_graph",
                    content="知识图谱查询结果",
                    confidence=0.8
                ))
            if realtime_data:
                sources.append(SourceInfo(
                    type="realtime_data",
                    content="实时传感器数据",
                    confidence=0.9
                ))
            
            # 步骤6: 解析并格式化响应
            response = response_parser.parse_llm_response(
                llm_response,
                sources,
                session_id
            )
            
            logger.info(f"查询处理完成，置信度: {response.confidence:.2f}")
            return response
            
        except Exception as e:
            logger.error(f"处理查询失败: {e}")
            # 返回错误响应
            return ChatResponse(
                answer=f"抱歉，处理您的查询时出现错误: {str(e)}。请稍后重试或联系管理员。",
                sources=[],
                confidence=0.0,
                suggested_actions=[],
                session_id=session_id
            )
    
    async def close(self):
        """关闭所有连接"""
        try:
            await neo4j_service.close()
            influxdb_service.close()
            self._initialized = False
            logger.info("Orchestrator已关闭")
        except Exception as e:
            logger.error(f"关闭Orchestrator失败: {e}")


# 全局协调器实例
orchestrator = Orchestrator()

