"""
交互日志SQLAlchemy ORM模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base


class InteractionLog(Base):
    """交互日志表模型"""
    __tablename__ = "interaction_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(100), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    query = Column(Text, nullable=False)
    answer = Column(Text, nullable=True)
    sources = Column(JSON, nullable=True)  # 存储来源信息的JSON
    rating = Column(Integer, nullable=True)  # 1: 点赞, -1: 点踩, NULL: 未评价
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # 关系
    user = relationship("User", backref="interaction_logs")
    
    def __repr__(self):
        return f"<InteractionLog(id={self.id}, session_id={self.session_id}, rating={self.rating})>"

