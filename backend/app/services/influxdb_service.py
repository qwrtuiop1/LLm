"""
InfluxDB时序数据服务
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import ASYNCHRONOUS
from app.config import settings
from app.utils.logger import logger
from app.utils.exceptions import InfluxDBError


class InfluxDBService:
    """InfluxDB服务类"""
    
    def __init__(self):
        self.client = None
        self.write_api = None
        self.query_api = None
        self._connected = False
    
    def connect(self):
        """连接InfluxDB"""
        try:
            self.client = InfluxDBClient(
                url=settings.INFLUXDB_URL,
                token=settings.INFLUXDB_TOKEN,
                org=settings.INFLUXDB_ORG
            )
            self.write_api = self.client.write_api(write_options=ASYNCHRONOUS)
            self.query_api = self.client.query_api()
            self._connected = True
            logger.info("InfluxDB连接成功")
        except Exception as e:
            logger.warning(f"InfluxDB连接失败: {e}")
            self._connected = False
            # 开发模式：不抛出异常，允许服务继续启动
            raise InfluxDBError(f"连接InfluxDB失败: {str(e)}")
    
    def close(self):
        """关闭连接"""
        if self.write_api:
            self.write_api.close()
        if self.client:
            self.client.close()
        self._connected = False
        logger.info("InfluxDB连接已关闭")
    
    def get_realtime_data(
        self,
        device_id: str,
        sensors: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        获取实时传感器数据
        
        Args:
            device_id: 设备ID
            sensors: 传感器名称列表，None表示查询所有
            
        Returns:
            传感器数据列表
        """
        if not self._connected:
            self.connect()
        
        try:
            # 构建查询
            sensor_filter = ""
            if sensors:
                sensor_list = "|> filter(fn: (r) => " + " or ".join(
                    [f'r["sensor_name"] == "{s}"' for s in sensors]
                ) + ")"
            else:
                sensor_list = ""
            
            query = f'''
            from(bucket: "{settings.INFLUXDB_BUCKET}")
              |> range(start: -5m)
              |> filter(fn: (r) => r["_measurement"] == "sensor_data")
              |> filter(fn: (r) => r["device_id"] == "{device_id}")
              {sensor_list}
              |> last()
            '''
            
            result = self.query_api.query(org=settings.INFLUXDB_ORG, query=query)
            
            data_list = []
            for table in result:
                for record in table.records:
                    data_list.append({
                        "name": record.values.get("sensor_name", ""),
                        "value": record.get_value(),
                        "status": record.values.get("status", 0),
                        "unit": record.values.get("unit", ""),
                        "timestamp": record.get_time()
                    })
            
            return data_list
        except Exception as e:
            logger.error(f"InfluxDB查询失败: {e}")
            raise InfluxDBError(f"查询实时数据失败: {str(e)}")
    
    def get_historical_trend(
        self,
        device_id: str,
        sensor: str,
        time_range: str = "1h"
    ) -> List[Dict[str, Any]]:
        """
        获取历史趋势数据
        
        Args:
            device_id: 设备ID
            sensor: 传感器名称
            time_range: 时间范围，如 "1h", "24h", "7d"
            
        Returns:
            历史数据点列表
        """
        if not self._connected:
            self.connect()
        
        try:
            query = f'''
            from(bucket: "{settings.INFLUXDB_BUCKET}")
              |> range(start: -{time_range})
              |> filter(fn: (r) => r["_measurement"] == "sensor_data")
              |> filter(fn: (r) => r["device_id"] == "{device_id}")
              |> filter(fn: (r) => r["sensor_name"] == "{sensor}")
              |> aggregateWindow(every: 1m, fn: mean, createEmpty: false)
              |> yield(name: "mean")
            '''
            
            result = self.query_api.query(org=settings.INFLUXDB_ORG, query=query)
            
            data_points = []
            for table in result:
                for record in table.records:
                    data_points.append({
                        "timestamp": record.get_time(),
                        "value": record.get_value()
                    })
            
            return data_points
        except Exception as e:
            logger.error(f"InfluxDB查询历史数据失败: {e}")
            raise InfluxDBError(f"查询历史数据失败: {str(e)}")
    
    def write_sensor_data(
        self,
        device_id: str,
        sensor_name: str,
        value: float,
        status: int = 0,
        tags: Optional[Dict[str, str]] = None
    ):
        """
        写入传感器数据（用于测试或数据采集）
        
        Args:
            device_id: 设备ID
            sensor_name: 传感器名称
            value: 传感器值
            status: 状态（0-正常, 1-警告, 2-报警）
            tags: 额外标签
        """
        if not self._connected:
            self.connect()
        
        try:
            point = Point("sensor_data") \
                .tag("device_id", device_id) \
                .tag("sensor_name", sensor_name) \
                .field("value", value) \
                .field("status", status)
            
            if tags:
                for key, val in tags.items():
                    point = point.tag(key, val)
            
            self.write_api.write(
                bucket=settings.INFLUXDB_BUCKET,
                org=settings.INFLUXDB_ORG,
                record=point
            )
        except Exception as e:
            logger.error(f"InfluxDB写入数据失败: {e}")
            raise InfluxDBError(f"写入数据失败: {str(e)}")


# 全局服务实例
influxdb_service = InfluxDBService()

