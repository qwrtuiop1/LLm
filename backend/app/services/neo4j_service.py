"""
Neo4j知识图谱服务
"""
from typing import List, Dict, Any, Optional
from neo4j import AsyncGraphDatabase
from app.config import settings
from app.utils.logger import logger
from app.utils.exceptions import Neo4jError


class Neo4jService:
    """Neo4j服务类"""
    
    def __init__(self):
        self.driver = None
        self._connected = False
    
    async def connect(self):
        """连接Neo4j数据库"""
        try:
            self.driver = AsyncGraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
            )
            # 验证连接
            await self.driver.verify_connectivity()
            self._connected = True
            logger.info("Neo4j连接成功")
        except Exception as e:
            logger.warning(f"Neo4j连接失败: {e}")
            self._connected = False
            # 开发模式：不抛出异常，允许服务继续启动
            raise Neo4jError(f"连接Neo4j失败: {str(e)}")
    
    async def close(self):
        """关闭连接"""
        if self.driver:
            await self.driver.close()
            self._connected = False
            logger.info("Neo4j连接已关闭")
    
    async def _execute_query(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """执行Cypher查询"""
        if not self._connected:
            await self.connect()
        
        try:
            async with self.driver.session(database=settings.NEO4J_DATABASE) as session:
                result = await session.run(query, parameters or {})
                records = await result.data()
                return records
        except Exception as e:
            logger.error(f"Neo4j查询失败: {e}, 查询: {query}")
            raise Neo4jError(f"查询失败: {str(e)}")
    
    async def query_faults_by_component(self, component_name: str) -> List[Dict[str, Any]]:
        """
        根据部件名称查询相关故障
        
        Args:
            component_name: 部件名称
            
        Returns:
            故障列表
        """
        query = """
        MATCH (c:Component {name: $component_name})-[:HAS_FAULT]->(f:Fault)
        OPTIONAL MATCH (f)-[:RESOLVED_BY]->(s:Solution)
        RETURN f.id as fault_id, f.description as description,
               collect(DISTINCT s.id) as solution_ids,
               collect(DISTINCT s.description) as solution_descriptions
        """
        return await self._execute_query(query, {"component_name": component_name})
    
    async def query_solutions_by_fault(self, fault_id: str) -> List[Dict[str, Any]]:
        """
        根据故障ID查询解决方案
        
        Args:
            fault_id: 故障ID
            
        Returns:
            解决方案列表
        """
        query = """
        MATCH (f:Fault {id: $fault_id})-[:RESOLVED_BY]->(s:Solution)
        RETURN s.id as solution_id, s.description as description,
               s.steps as steps, s.required_parts as required_parts,
               s.estimated_time as estimated_time
        """
        return await self._execute_query(query, {"fault_id": fault_id})
    
    async def query_device_components(self, device_id: str) -> List[Dict[str, Any]]:
        """
        查询设备的所有部件
        
        Args:
            device_id: 设备ID
            
        Returns:
            部件列表
        """
        query = """
        MATCH (d:Device {id: $device_id})-[:HAS_COMPONENT]->(c:Component)
        RETURN c.id as component_id, c.name as name, c.type as type
        """
        return await self._execute_query(query, {"device_id": device_id})
    
    async def query_faults_by_entities(self, entities: List[str]) -> List[Dict[str, Any]]:
        """
        根据实体列表查询相关故障（模糊匹配）
        
        Args:
            entities: 实体名称列表
            
        Returns:
            故障列表
        """
        # 构建查询，支持多个实体的模糊匹配
        query = """
        MATCH (f:Fault)
        WHERE ANY(entity IN $entities WHERE 
            f.description CONTAINS entity OR
            EXISTS((f)<-[:HAS_FAULT]-(:Component {name: entity}))
        )
        OPTIONAL MATCH (f)<-[:HAS_FAULT]-(c:Component)
        OPTIONAL MATCH (f)-[:RESOLVED_BY]->(s:Solution)
        RETURN DISTINCT f.id as fault_id, f.description as description,
               collect(DISTINCT c.name) as components,
               collect(DISTINCT s.id) as solution_ids
        LIMIT 20
        """
        return await self._execute_query(query, {"entities": entities})
    
    async def query_related_faults(self, fault_id: str) -> List[Dict[str, Any]]:
        """
        查询相关故障（通过共同部件关联）
        
        Args:
            fault_id: 故障ID
            
        Returns:
            相关故障列表
        """
        query = """
        MATCH (f1:Fault {id: $fault_id})<-[:HAS_FAULT]-(c:Component)-[:HAS_FAULT]->(f2:Fault)
        WHERE f1 <> f2
        RETURN DISTINCT f2.id as fault_id, f2.description as description,
               c.name as common_component
        LIMIT 10
        """
        return await self._execute_query(query, {"fault_id": fault_id})
    
    async def get_graph_data(self, center_node_id: Optional[str] = None, depth: int = 2, limit: int = 50) -> Dict[str, Any]:
        """
        获取图谱可视化数据
        
        Args:
            center_node_id: 中心节点ID（可选）
            depth: 查询深度
            limit: 节点数量限制
            
        Returns:
            包含nodes和edges的字典
        """
        if center_node_id:
            # 从指定节点开始查询
            query = f"""
            MATCH path = (start)-[*1..{depth}]-(connected)
            WHERE start.id = $center_id OR start.name = $center_id
            WITH path, start, connected
            LIMIT {limit}
            UNWIND nodes(path) as node
            UNWIND relationships(path) as rel
            RETURN DISTINCT 
                collect(DISTINCT {{
                    id: id(node),
                    label: labels(node)[0],
                    properties: properties(node)
                }}) as nodes,
                collect(DISTINCT {{
                    id: id(rel),
                    type: type(rel),
                    start: id(startNode(rel)),
                    end: id(endNode(rel)),
                    properties: properties(rel)
                }}) as edges
            """
            results = await self._execute_query(query, {"center_id": center_node_id})
        else:
            # 查询所有节点和关系
            query = f"""
            MATCH (n)
            OPTIONAL MATCH (n)-[r]->(m)
            WITH n, r, m
            LIMIT {limit}
            RETURN 
                collect(DISTINCT {{
                    id: id(n),
                    label: labels(n)[0],
                    properties: properties(n)
                }}) as nodes,
                collect(DISTINCT {{
                    id: id(r),
                    type: type(r),
                    start: id(n),
                    end: id(m),
                    properties: properties(r)
                }}) as edges
            """
            results = await self._execute_query(query)
        
        if results:
            return {
                "nodes": results[0].get("nodes", []),
                "edges": results[0].get("edges", [])
            }
        return {"nodes": [], "edges": []}
    
    async def search_nodes(self, keyword: str, node_type: Optional[str] = None, limit: int = 20) -> List[Dict[str, Any]]:
        """
        搜索节点
        
        Args:
            keyword: 搜索关键词
            node_type: 节点类型（可选）
            limit: 返回数量限制
            
        Returns:
            节点列表
        """
        if node_type:
            query = f"""
            MATCH (n:{node_type})
            WHERE n.name CONTAINS $keyword OR n.id CONTAINS $keyword OR n.description CONTAINS $keyword
            RETURN id(n) as id, labels(n)[0] as label, properties(n) as properties
            LIMIT {limit}
            """
        else:
            query = f"""
            MATCH (n)
            WHERE n.name CONTAINS $keyword OR n.id CONTAINS $keyword OR n.description CONTAINS $keyword
            RETURN id(n) as id, labels(n)[0] as label, properties(n) as properties
            LIMIT {limit}
            """
        return await self._execute_query(query, {"keyword": keyword})
    
    async def get_node_detail(self, node_id: int) -> Optional[Dict[str, Any]]:
        """
        获取节点详情
        
        Args:
            node_id: 节点内部ID
            
        Returns:
            节点详情
        """
        query = """
        MATCH (n)
        WHERE id(n) = $node_id
        OPTIONAL MATCH (n)-[r]-(connected)
        RETURN 
            id(n) as id,
            labels(n) as labels,
            properties(n) as properties,
            collect(DISTINCT {
                relationship: type(r),
                direction: CASE WHEN startNode(r) = n THEN 'out' ELSE 'in' END,
                node: {
                    id: id(connected),
                    label: labels(connected)[0],
                    properties: properties(connected)
                }
            }) as connections
        """
        results = await self._execute_query(query, {"node_id": node_id})
        return results[0] if results else None
    
    async def create_node(self, label: str, properties: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建节点（管理员功能）
        
        Args:
            label: 节点标签
            properties: 节点属性
            
        Returns:
            创建的节点信息
        """
        props_str = ", ".join([f"n.{k} = ${k}" for k in properties.keys()])
        query = f"""
        CREATE (n:{label} {{{props_str}}})
        RETURN id(n) as id, labels(n)[0] as label, properties(n) as properties
        """
        results = await self._execute_query(query, properties)
        return results[0] if results else {}
    
    async def update_node(self, node_id: int, properties: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新节点（管理员功能）
        
        Args:
            node_id: 节点内部ID
            properties: 要更新的属性
            
        Returns:
            更新后的节点信息
        """
        props_str = ", ".join([f"n.{k} = ${k}" for k in properties.keys()])
        query = f"""
        MATCH (n)
        WHERE id(n) = $node_id
        SET {props_str}
        RETURN id(n) as id, labels(n)[0] as label, properties(n) as properties
        """
        params = {"node_id": node_id, **properties}
        results = await self._execute_query(query, params)
        return results[0] if results else {}
    
    async def delete_node(self, node_id: int) -> bool:
        """
        删除节点（管理员功能）
        
        Args:
            node_id: 节点内部ID
            
        Returns:
            是否删除成功
        """
        query = """
        MATCH (n)
        WHERE id(n) = $node_id
        DETACH DELETE n
        RETURN count(n) as deleted
        """
        results = await self._execute_query(query, {"node_id": node_id})
        return results[0].get("deleted", 0) > 0 if results else False
    
    async def create_relationship(self, start_id: int, end_id: int, rel_type: str, properties: Optional[Dict[str, Any]] = None) -> bool:
        """
        创建关系（管理员功能）
        
        Args:
            start_id: 起始节点ID
            end_id: 结束节点ID
            rel_type: 关系类型
            properties: 关系属性（可选）
            
        Returns:
            是否创建成功
        """
        if properties:
            props_str = " {" + ", ".join([f"{k}: ${k}" for k in properties.keys()]) + "}"
            query = f"""
            MATCH (a), (b)
            WHERE id(a) = $start_id AND id(b) = $end_id
            CREATE (a)-[r:{rel_type}{props_str}]->(b)
            RETURN r
            """
            params = {"start_id": start_id, "end_id": end_id, **properties}
        else:
            query = f"""
            MATCH (a), (b)
            WHERE id(a) = $start_id AND id(b) = $end_id
            CREATE (a)-[r:{rel_type}]->(b)
            RETURN r
            """
            params = {"start_id": start_id, "end_id": end_id}
        
        results = await self._execute_query(query, params)
        return len(results) > 0
    
    async def delete_relationship(self, rel_id: int) -> bool:
        """
        删除关系（管理员功能）
        
        Args:
            rel_id: 关系内部ID
            
        Returns:
            是否删除成功
        """
        query = """
        MATCH ()-[r]->()
        WHERE id(r) = $rel_id
        DELETE r
        RETURN count(r) as deleted
        """
        results = await self._execute_query(query, {"rel_id": rel_id})
        return results[0].get("deleted", 0) > 0 if results else False
    
    async def get_statistics(self) -> Dict[str, Any]:
        """
        获取图谱统计信息
        
        Returns:
            统计信息
        """
        query = """
        MATCH (n)
        WITH labels(n) as labels, count(n) as count
        UNWIND labels as label
        WITH label, sum(count) as node_count
        RETURN collect({label: label, count: node_count}) as node_stats
        """
        node_results = await self._execute_query(query)
        
        query2 = """
        MATCH ()-[r]->()
        WITH type(r) as rel_type, count(r) as count
        RETURN collect({type: rel_type, count: count}) as rel_stats
        """
        rel_results = await self._execute_query(query2)
        
        return {
            "nodes": node_results[0].get("node_stats", []) if node_results else [],
            "relationships": rel_results[0].get("rel_stats", []) if rel_results else []
        }


# 全局服务实例
neo4j_service = Neo4jService()

