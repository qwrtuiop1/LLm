"""
自定义异常类
"""
from typing import Optional, Dict, Any


class PVDiagnosisException(Exception):
    """基础异常类"""
    
    def __init__(
        self,
        message: str,
        code: str = "GENERAL_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(self.message)


class DatabaseError(PVDiagnosisException):
    """数据库错误"""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, code="DATABASE_ERROR", details=details)


class Neo4jError(PVDiagnosisException):
    """Neo4j图数据库错误"""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, code="NEO4J_ERROR", details=details)


class InfluxDBError(PVDiagnosisException):
    """InfluxDB时序数据库错误"""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, code="INFLUXDB_ERROR", details=details)


class LLMError(PVDiagnosisException):
    """LLM推理错误"""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, code="LLM_ERROR", details=details)


class ValidationError(PVDiagnosisException):
    """数据验证错误"""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, code="VALIDATION_ERROR", details=details)

