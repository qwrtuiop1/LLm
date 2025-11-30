"""
知识图谱查询API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

from app.models.knowledge import KnowledgeQueryRequest, KnowledgeQueryResponse, FaultInfo, SolutionInfo, ComponentInfo
from app.services.neo4j_service import neo4j_service
from app.api.deps import get_db_session, get_current_user_required
from app.schemas.user import User
from app.utils.logger import logger

router = APIRouter()


def require_admin(current_user: User = Depends(get_current_user_required)) -> User:
    """要求管理员权限"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user


@router.post("/query", response_model=KnowledgeQueryResponse, summary="知识图谱查询接口")
async def query_knowledge(request: KnowledgeQueryRequest):
    """
    知识图谱查询接口
    
    - **entities**: 实体列表（设备、部件、故障等）
    - **query_type**: 查询类型（fault/solution/component）
    """
    try:
        if not request.entities:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="实体列表不能为空"
            )
        
        # 根据查询类型执行不同查询
        faults = []
        solutions = []
        components = []
        
        if request.query_type == "fault":
            # 查询故障
            results = await neo4j_service.query_faults_by_entities(request.entities)
            for result in results:
                faults.append(FaultInfo(
                    id=result.get("fault_id", ""),
                    description=result.get("description", ""),
                    components=result.get("components", []),
                    solutions=result.get("solution_ids", [])
                ))
        
        elif request.query_type == "solution":
            # 查询解决方案（需要先找到故障）
            fault_results = await neo4j_service.query_faults_by_entities(request.entities)
            for fault_result in fault_results:
                fault_id = fault_result.get("fault_id")
                if fault_id:
                    solution_results = await neo4j_service.query_solutions_by_fault(fault_id)
                    for sol_result in solution_results:
                        solutions.append(SolutionInfo(
                            id=sol_result.get("solution_id", ""),
                            description=sol_result.get("description", ""),
                            steps=sol_result.get("steps", []),
                            required_parts=sol_result.get("required_parts", []),
                            estimated_time=sol_result.get("estimated_time")
                        ))
        
        elif request.query_type == "component":
            # 查询部件
            # 如果实体中包含设备ID，直接查询该设备的部件
            # 否则通过部件名称模糊匹配
            for entity in request.entities:
                # 尝试作为设备ID查询
                try:
                    device_components = await neo4j_service.query_device_components(entity)
                    for comp_result in device_components:
                        components.append(ComponentInfo(
                            id=comp_result.get("component_id", ""),
                            name=comp_result.get("name", ""),
                            device_id=entity,
                            fault_count=None  # 可以后续添加统计
                        ))
                except Exception:
                    # 如果不是设备ID，尝试作为部件名称查询
                    # 通过故障关联查询部件
                    fault_results = await neo4j_service.query_faults_by_entities([entity])
                    component_names = set()
                    for fault_result in fault_results:
                        comps = fault_result.get("components", [])
                        component_names.update(comps)
                    
                    # 为每个找到的部件创建ComponentInfo
                    for comp_name in component_names:
                        components.append(ComponentInfo(
                            id=f"comp_{comp_name}",  # 临时ID
                            name=comp_name,
                            device_id="",  # 未知设备
                            fault_count=len([f for f in fault_results if comp_name in f.get("components", [])])
                        ))
        
        total_count = len(faults) + len(solutions) + len(components)
        
        return KnowledgeQueryResponse(
            faults=faults,
            solutions=solutions,
            components=components,
            total_count=total_count
        )
        
    except Exception as e:
        logger.error(f"知识图谱查询失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询失败: {str(e)}"
        )


@router.get("/graph", summary="获取图谱可视化数据")
async def get_graph_data(
    center_node_id: Optional[str] = Query(None, description="中心节点ID（可选）"),
    depth: int = Query(2, description="查询深度", ge=1, le=5),
    limit: int = Query(50, description="节点数量限制", ge=1, le=200)
):
    """
    获取知识图谱可视化数据
    
    - **center_node_id**: 中心节点ID，如果提供则以此节点为中心展开
    - **depth**: 查询深度（1-5）
    - **limit**: 返回节点数量限制
    
    返回格式：
    ```json
    {
        "nodes": [
            {
                "id": 123,
                "label": "Device",
                "properties": {"id": "PECVD_01", "type": "PECVD"}
            }
        ],
        "edges": [
            {
                "id": 456,
                "type": "HAS_COMPONENT",
                "start": 123,
                "end": 124,
                "properties": {}
            }
        ]
    }
    ```
    """
    try:
        if not neo4j_service._connected:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Neo4j服务未连接，请先启动Neo4j数据库"
            )
        
        data = await neo4j_service.get_graph_data(center_node_id, depth, limit)
        return data
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取图谱数据失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取图谱数据失败: {str(e)}"
        )


@router.get("/search", summary="搜索节点")
async def search_nodes(
    keyword: str = Query(..., description="搜索关键词", min_length=1),
    node_type: Optional[str] = Query(None, description="节点类型过滤（如Device、Component、Fault）"),
    limit: int = Query(20, description="返回数量限制", ge=1, le=100)
):
    """
    搜索知识图谱中的节点
    
    - **keyword**: 搜索关键词（匹配节点名称、ID或描述）
    - **node_type**: 节点类型过滤（可选）
    - **limit**: 返回数量限制
    """
    try:
        if not neo4j_service._connected:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Neo4j服务未连接"
            )
        
        results = await neo4j_service.search_nodes(keyword, node_type, limit)
        return {
            "nodes": results,
            "total": len(results)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"搜索节点失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"搜索失败: {str(e)}"
        )


@router.get("/node/{node_id}", summary="获取节点详情")
async def get_node_detail(node_id: int):
    """
    获取指定节点的详细信息，包括所有连接关系
    
    - **node_id**: 节点内部ID
    """
    try:
        if not neo4j_service._connected:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Neo4j服务未连接"
            )
        
        node = await neo4j_service.get_node_detail(node_id)
        if not node:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="节点不存在"
            )
        return node
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取节点详情失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取节点详情失败: {str(e)}"
        )


@router.get("/statistics", summary="获取图谱统计信息")
async def get_statistics():
    """
    获取知识图谱的统计信息
    
    返回各类型节点和关系的数量统计
    """
    try:
        if not neo4j_service._connected:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Neo4j服务未连接"
            )
        
        stats = await neo4j_service.get_statistics()
        return stats
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取统计信息失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取统计信息失败: {str(e)}"
        )


# 管理员功能：节点和关系管理
class CreateNodeRequest(BaseModel):
    """创建节点请求"""
    label: str = Field(..., description="节点标签（如Device、Component、Fault）")
    properties: Dict[str, Any] = Field(..., description="节点属性")


class UpdateNodeRequest(BaseModel):
    """更新节点请求"""
    properties: Dict[str, Any] = Field(..., description="要更新的属性")


class CreateRelationshipRequest(BaseModel):
    """创建关系请求"""
    start_id: int = Field(..., description="起始节点ID")
    end_id: int = Field(..., description="结束节点ID")
    rel_type: str = Field(..., description="关系类型（如HAS_COMPONENT、HAS_FAULT）")
    properties: Optional[Dict[str, Any]] = Field(None, description="关系属性（可选）")


@router.post("/node", summary="创建节点（管理员）")
async def create_node(
    request: CreateNodeRequest,
    current_user: User = Depends(require_admin)
):
    """
    创建新节点（需要管理员权限）
    
    - **label**: 节点标签
    - **properties**: 节点属性字典
    """
    try:
        if not neo4j_service._connected:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Neo4j服务未连接"
            )
        
        node = await neo4j_service.create_node(request.label, request.properties)
        return {
            "status": "success",
            "node": node
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"创建节点失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建节点失败: {str(e)}"
        )


@router.put("/node/{node_id}", summary="更新节点（管理员）")
async def update_node(
    node_id: int,
    request: UpdateNodeRequest,
    current_user: User = Depends(require_admin)
):
    """
    更新节点属性（需要管理员权限）
    
    - **node_id**: 节点内部ID
    - **properties**: 要更新的属性
    """
    try:
        if not neo4j_service._connected:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Neo4j服务未连接"
            )
        
        node = await neo4j_service.update_node(node_id, request.properties)
        return {
            "status": "success",
            "node": node
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新节点失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新节点失败: {str(e)}"
        )


@router.delete("/node/{node_id}", summary="删除节点（管理员）")
async def delete_node(
    node_id: int,
    current_user: User = Depends(require_admin)
):
    """
    删除节点（需要管理员权限）
    
    - **node_id**: 节点内部ID
    """
    try:
        if not neo4j_service._connected:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Neo4j服务未连接"
            )
        
        success = await neo4j_service.delete_node(node_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="节点不存在"
            )
        return {"status": "success", "message": "节点已删除"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除节点失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除节点失败: {str(e)}"
        )


@router.post("/relationship", summary="创建关系（管理员）")
async def create_relationship(
    request: CreateRelationshipRequest,
    current_user: User = Depends(require_admin)
):
    """
    创建节点之间的关系（需要管理员权限）
    
    - **start_id**: 起始节点ID
    - **end_id**: 结束节点ID
    - **rel_type**: 关系类型
    - **properties**: 关系属性（可选）
    """
    try:
        if not neo4j_service._connected:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Neo4j服务未连接"
            )
        
        success = await neo4j_service.create_relationship(
            request.start_id,
            request.end_id,
            request.rel_type,
            request.properties
        )
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="创建关系失败，请检查节点ID是否存在"
            )
        return {"status": "success", "message": "关系已创建"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"创建关系失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建关系失败: {str(e)}"
        )


@router.delete("/relationship/{rel_id}", summary="删除关系（管理员）")
async def delete_relationship(
    rel_id: int,
    current_user: User = Depends(require_admin)
):
    """
    删除关系（需要管理员权限）
    
    - **rel_id**: 关系内部ID
    """
    try:
        if not neo4j_service._connected:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Neo4j服务未连接"
            )
        
        success = await neo4j_service.delete_relationship(rel_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="关系不存在"
            )
        return {"status": "success", "message": "关系已删除"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除关系失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除关系失败: {str(e)}"
        )

