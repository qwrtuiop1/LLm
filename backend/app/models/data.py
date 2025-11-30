"""
实时数据查询相关Pydantic模型
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class SensorData(BaseModel):
    """传感器数据模型"""
    name: str = Field(..., description="传感器名称")
    value: float = Field(..., description="传感器值")
    status: int = Field(..., description="状态：0-正常, 1-警告, 2-报警")
    unit: Optional[str] = Field(None, description="单位")
    timestamp: Optional[datetime] = Field(None, description="数据时间戳")


class RealtimeDataRequest(BaseModel):
    """实时数据查询请求模型（用于POST请求）"""
    device_id: str = Field(..., description="设备ID", min_length=1, max_length=50)
    sensors: Optional[List[str]] = Field(None, description="传感器名称列表，为空则查询所有")
    time_range: Optional[str] = Field("1h", description="时间范围，如 1h, 24h, 7d")


class RealtimeDataResponse(BaseModel):
    """实时数据查询响应模型"""
    device_id: str = Field(..., description="设备ID")
    timestamp: datetime = Field(..., description="数据时间戳")
    sensors: List[SensorData] = Field(default_factory=list, description="传感器数据列表")
    trends: Optional[Dict[str, List[float]]] = Field(None, description="历史趋势数据，key为传感器名称")


class HistoricalDataRequest(BaseModel):
    """历史数据查询请求模型"""
    device_id: str = Field(..., description="设备ID")
    sensor: str = Field(..., description="传感器名称")
    start_time: datetime = Field(..., description="开始时间")
    end_time: datetime = Field(..., description="结束时间")
    interval: Optional[str] = Field("1m", description="采样间隔：1m, 5m, 1h等")


class HistoricalDataResponse(BaseModel):
    """历史数据查询响应模型"""
    device_id: str = Field(..., description="设备ID")
    sensor: str = Field(..., description="传感器名称")
    data_points: List[Dict[str, Any]] = Field(..., description="数据点列表，每个包含timestamp和value")
    statistics: Optional[Dict[str, float]] = Field(None, description="统计信息：min, max, avg, std")

