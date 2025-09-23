from sqlalchemy import Column, String, Integer, DateTime, JSON, Text
from sqlalchemy.sql import func

from backend.database.base_class import Base

class Report(Base):
    id = Column(Integer, primary_key=True,nullable=False, index=True)
    query = Column(String, nullable=False,index=True)
    summary = Column(Text, nullable=False)
    sources = Column(JSON, nullable=False)
    imp_points = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def to_dict(self):
        return {
            "id": self.id,
            "query": self.query,
            "summary": self.summary,
            "sources": self.sources if isinstance(self.sources, list) else [],
            "imp_points": self.imp_points if isinstance(self.imp_points, list) else [],
            "created_at": self.created_at.isoformat() if self.created_at else ""  #type:ignore
        }