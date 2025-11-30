"""
知识图谱查询相关Pydantic模型
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class KnowledgeQueryRequest(BaseModel):
    """知识图谱查询请求模型"""
    entities: List[str] = Field(..., description="实体列表", min_items=1)
    query_type: str = Field(
        "fault",
        description="查询类型：fault（故障）| solution（解决方案）| component（部件）"
    )


class FaultInfo(BaseModel):
    """故障信息模型"""
    id: str = Field(..., description="故障ID")
    description: str = Field(..., description="故障描述")
    components: List[str] = Field(default_factory=list, description="相关部件列表")
    solutions: List[str] = Field(default_factory=list, description="解决方案ID列表")
    frequency: Optional[int] = Field(None, description="发生频率")


class SolutionInfo(BaseModel):
    """解决方案信息模型"""
    id: str = Field(..., description="解决方案ID")
    description: str = Field(..., description="解决方案描述")
    steps: List[str] = Field(default_factory=list, description="解决步骤列表")
    required_parts: List[str] = Field(default_factory=list, description="所需备件列表")
    estimated_time: Optional[int] = Field(None, description="预估时间（分钟）")


class ComponentInfo(BaseModel):
    """部件信息模型"""
    id: str = Field(..., description="部件ID")
    name: str = Field(..., description="部件名称")
    device_id: str = Field(..., description="所属设备ID")
    fault_count: Optional[int] = Field(None, description="关联故障数量")


class KnowledgeQueryResponse(BaseModel):
    """知识图谱查询响应模型"""
    faults: List[FaultInfo] = Field(default_factory=list, description="故障列表")
    solutions: List[SolutionInfo] = Field(default_factory=list, description="解决方案列表")
    components: List[ComponentInfo] = Field(default_factory=list, description="部件列表")
    total_count: int = Field(..., description="总结果数")

