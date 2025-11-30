"""
实时数据查询API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import Optional, List

from app.models.data import RealtimeDataResponse, SensorData, HistoricalDataRequest, HistoricalDataResponse
from app.services.influxdb_service import influxdb_service
from app.utils.logger import logger
from app.utils.validators import validate_device_id, validate_sensor_name, validate_time_range
from datetime import datetime

router = APIRouter()


@router.get("/realtime", response_model=RealtimeDataResponse, summary="实时数据查询接口")
async def get_realtime_data(
    device_id: str = Query(..., description="设备ID"),
    sensors: Optional[str] = Query(None, description="传感器名称列表，逗号分隔"),
    time_range: str = Query("1h", description="时间范围，如 1h, 24h, 7d")
):
    """
    实时数据查询接口（GET方式）
    
    - **device_id**: 设备ID（必需）
    - **sensors**: 传感器名称列表，逗号分隔（可选）
    - **time_range**: 时间范围（可选，默认1h）
    """
    try:
        # 验证输入
        if not validate_device_id(device_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="设备ID格式无效"
            )
        
        if not validate_time_range(time_range):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="时间范围格式无效，应为如 1h, 24h, 7d 的格式"
            )
        
        # 解析传感器列表
        sensor_list = None
        if sensors:
            sensor_list = [s.strip() for s in sensors.split(",")]
            # 验证每个传感器名称
            for sensor in sensor_list:
                if not validate_sensor_name(sensor):
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"传感器名称格式无效: {sensor}"
                    )
        
        # 查询实时数据
        sensor_data_list = influxdb_service.get_realtime_data(device_id, sensor_list)
        
        # 转换为响应模型
        sensors_response = []
        trends = {}
        
        for data in sensor_data_list:
            sensors_response.append(SensorData(
                name=data.get("name", ""),
                value=data.get("value", 0.0),
                status=data.get("status", 0),
                unit=data.get("unit", ""),
                timestamp=data.get("timestamp")
            ))
            
            # 获取历史趋势（仅对第一个传感器，避免过多查询）
            if len(trends) == 0 and data.get("name"):
                try:
                    trend_data = influxdb_service.get_historical_trend(
                        device_id,
                        data["name"],
                        time_range
                    )
                    trends[data["name"]] = [point.get("value", 0.0) for point in trend_data]
                except Exception as e:
                    logger.warning(f"获取趋势数据失败: {e}")
        
        return RealtimeDataResponse(
            device_id=device_id,
            timestamp=datetime.now(),
            sensors=sensors_response,
            trends=trends if trends else None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"查询实时数据失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询失败: {str(e)}"
        )


@router.post("/historical", response_model=HistoricalDataResponse, summary="历史数据查询接口")
async def get_historical_data(request: HistoricalDataRequest):
    """
    历史数据查询接口（POST方式）
    
    - **device_id**: 设备ID
    - **sensor**: 传感器名称
    - **start_time**: 开始时间
    - **end_time**: 结束时间
    - **interval**: 采样间隔（可选）
    """
    try:
        # 验证输入
        if not validate_device_id(request.device_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="设备ID格式无效"
            )
        
        if not validate_sensor_name(request.sensor):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="传感器名称格式无效"
            )
        
        # 计算时间范围
        time_diff = request.end_time - request.start_time
        if time_diff.total_seconds() < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="结束时间必须晚于开始时间"
            )
        
        # 查询历史数据
        # 计算时间范围字符串
        time_diff = request.end_time - request.start_time
        hours = int(time_diff.total_seconds() / 3600)
        time_range_str = f"{hours}h" if hours > 0 else "1h"
        
        # 获取历史趋势数据
        trend_data = influxdb_service.get_historical_trend(
            request.device_id,
            request.sensor,
            time_range_str
        )
        
        # 转换为数据点格式
        data_points = []
        values = []
        
        for point in trend_data:
            timestamp = point.get("timestamp")
            value = point.get("value", 0.0)
            values.append(value)
            data_points.append({
                "timestamp": timestamp,
                "value": value
            })
        
        # 计算统计信息
        if values:
            import statistics as stats
            statistics = {
                "min": min(values),
                "max": max(values),
                "avg": stats.mean(values),
                "std": stats.stdev(values) if len(values) > 1 else 0.0
            }
        else:
            statistics = {
                "min": 0.0,
                "max": 0.0,
                "avg": 0.0,
                "std": 0.0
            }
        
        return HistoricalDataResponse(
            device_id=request.device_id,
            sensor=request.sensor,
            data_points=data_points,
            statistics=statistics
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"查询历史数据失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询失败: {str(e)}"
        )

