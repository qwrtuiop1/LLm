"""
OPC UA数据采集客户端
"""
from typing import List, Dict, Any, Optional, Callable
from app.config import settings
from app.utils.logger import logger
from app.utils.exceptions import PVDiagnosisException

try:
    from asyncua import Client, ua
    ASYNCUA_AVAILABLE = True
except ImportError:
    ASYNCUA_AVAILABLE = False
    logger.warning("asyncua库未安装，OPC UA功能将不可用。请运行: pip install asyncua")


class OPCUAClient:
    """OPC UA客户端类"""
    
    def __init__(self):
        self.client = None
        self._connected = False
        self._subscriptions = []
    
    async def connect(self, endpoint_url: str, username: Optional[str] = None, password: Optional[str] = None):
        """
        连接OPC UA服务器
        
        Args:
            endpoint_url: OPC UA服务器端点URL，如 "opc.tcp://localhost:4840"
            username: 用户名（可选）
            password: 密码（可选）
        """
        if not ASYNCUA_AVAILABLE:
            raise PVDiagnosisException("asyncua库未安装，无法使用OPC UA功能")
        
        try:
            self.client = Client(url=endpoint_url)
            
            # 如果提供了用户名和密码，设置用户凭据
            if username and password:
                self.client.set_user(username)
                self.client.set_password(password)
            
            await self.client.connect()
            self._connected = True
            logger.info(f"OPC UA客户端连接成功: {endpoint_url}")
        except Exception as e:
            logger.error(f"OPC UA连接失败: {e}")
            self._connected = False
            raise PVDiagnosisException(f"连接OPC UA服务器失败: {str(e)}")
    
    async def subscribe_sensor_data(
        self,
        node_ids: List[str],
        callback: Callable[[str, Any, Any], None],
        sampling_interval: int = 1000
    ):
        """
        订阅传感器数据
        
        Args:
            node_ids: 节点ID列表（字符串格式，如 "ns=2;s=Temperature"）
            callback: 数据回调函数，签名: callback(node_id: str, value: Any, timestamp: Any)
            sampling_interval: 采样间隔（毫秒），默认1000ms
        """
        if not self._connected:
            raise PVDiagnosisException("OPC UA客户端未连接")
        
        if not ASYNCUA_AVAILABLE:
            raise PVDiagnosisException("asyncua库未安装")
        
        try:
            # 创建订阅
            subscription = await self.client.create_subscription(
                sampling_interval,
                callback
            )
            
            # 获取节点对象并订阅
            nodes = []
            for node_id in node_ids:
                node = self.client.get_node(node_id)
                nodes.append(node)
            
            # 订阅节点
            handler = await subscription.subscribe_data_change(nodes)
            self._subscriptions.append({
                "subscription": subscription,
                "handler": handler,
                "nodes": nodes
            })
            
            logger.info(f"成功订阅 {len(node_ids)} 个节点")
        except Exception as e:
            logger.error(f"订阅传感器数据失败: {e}")
            raise PVDiagnosisException(f"订阅失败: {str(e)}")
    
    async def read_node_value(self, node_id: str) -> Any:
        """
        读取节点值
        
        Args:
            node_id: 节点ID（字符串格式，如 "ns=2;s=Temperature"）
            
        Returns:
            节点值
        """
        if not self._connected:
            raise PVDiagnosisException("OPC UA客户端未连接")
        
        if not ASYNCUA_AVAILABLE:
            raise PVDiagnosisException("asyncua库未安装")
        
        try:
            node = self.client.get_node(node_id)
            value = await node.read_value()
            logger.debug(f"读取节点值成功: {node_id} = {value}")
            return value
        except Exception as e:
            logger.error(f"读取节点值失败: {e}, node_id: {node_id}")
            raise PVDiagnosisException(f"读取节点值失败: {str(e)}")
    
    async def write_node_value(self, node_id: str, value: Any, data_type: Optional[Any] = None):
        """
        写入节点值
        
        Args:
            node_id: 节点ID
            value: 要写入的值
            data_type: 数据类型（可选）
        """
        if not self._connected:
            raise PVDiagnosisException("OPC UA客户端未连接")
        
        if not ASYNCUA_AVAILABLE:
            raise PVDiagnosisException("asyncua库未安装")
        
        try:
            node = self.client.get_node(node_id)
            if data_type:
                variant = ua.Variant(value, data_type)
                await node.write_value(variant)
            else:
                await node.write_value(value)
            logger.info(f"写入节点值成功: {node_id} = {value}")
        except Exception as e:
            logger.error(f"写入节点值失败: {e}, node_id: {node_id}")
            raise PVDiagnosisException(f"写入节点值失败: {str(e)}")
    
    async def browse_nodes(self, node_id: str = "i=85") -> List[Dict[str, Any]]:
        """
        浏览节点（获取子节点列表）
        
        Args:
            node_id: 起始节点ID，默认为Objects文件夹
            
        Returns:
            子节点列表，每个节点包含id和name
        """
        if not self._connected:
            raise PVDiagnosisException("OPC UA客户端未连接")
        
        if not ASYNCUA_AVAILABLE:
            raise PVDiagnosisException("asyncua库未安装")
        
        try:
            node = self.client.get_node(node_id)
            children = await node.get_children()
            
            result = []
            for child in children:
                try:
                    name = await child.read_browse_name()
                    result.append({
                        "id": str(child.nodeid),
                        "name": name.Name
                    })
                except Exception:
                    continue
            
            return result
        except Exception as e:
            logger.error(f"浏览节点失败: {e}")
            raise PVDiagnosisException(f"浏览节点失败: {str(e)}")
    
    async def close(self):
        """关闭连接"""
        try:
            # 取消所有订阅
            for sub_info in self._subscriptions:
                try:
                    await sub_info["subscription"].delete()
                except Exception as e:
                    logger.warning(f"取消订阅失败: {e}")
            
            self._subscriptions.clear()
            
            # 断开连接
            if self.client:
                await self.client.disconnect()
            
            self._connected = False
            logger.info("OPC UA客户端已关闭")
        except Exception as e:
            logger.error(f"关闭OPC UA客户端失败: {e}")


# 全局客户端实例
opcua_client = OPCUAClient()

