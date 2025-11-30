"""
数据验证工具函数
"""
from typing import List, Optional
import re


def validate_device_id(device_id: str) -> bool:
    """
    验证设备ID格式
    
    Args:
        device_id: 设备ID
        
    Returns:
        是否有效
    """
    if not device_id or not isinstance(device_id, str):
        return False
    
    # 设备ID格式：字母数字下划线，长度3-50
    pattern = r'^[a-zA-Z0-9_]{3,50}$'
    return bool(re.match(pattern, device_id))


def validate_sensor_name(sensor_name: str) -> bool:
    """
    验证传感器名称格式
    
    Args:
        sensor_name: 传感器名称
        
    Returns:
        是否有效
    """
    if not sensor_name or not isinstance(sensor_name, str):
        return False
    
    # 传感器名称：字母数字下划线，长度2-50
    pattern = r'^[a-zA-Z0-9_]{2,50}$'
    return bool(re.match(pattern, sensor_name))


def validate_time_range(time_range: str) -> bool:
    """
    验证时间范围格式（如 "1h", "24h", "7d"）
    
    Args:
        time_range: 时间范围字符串
        
    Returns:
        是否有效
    """
    if not time_range or not isinstance(time_range, str):
        return False
    
    pattern = r'^(\d+)(h|d|m|s)$'
    return bool(re.match(pattern, time_range.lower()))


def validate_session_id(session_id: str) -> bool:
    """
    验证会话ID格式
    
    Args:
        session_id: 会话ID
        
    Returns:
        是否有效
    """
    if not session_id or not isinstance(session_id, str):
        return False
    
    # 会话ID：字母数字下划线连字符，长度10-100
    pattern = r'^[a-zA-Z0-9_-]{10,100}$'
    return bool(re.match(pattern, session_id))

