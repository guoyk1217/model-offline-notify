from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.sql import func
from backend.database.session import Base

class Platform(Base):
    __tablename__ = "platforms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    url = Column(String(255), nullable=False)
    type = Column(String(20), nullable=False) # rss, html
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Announcement(Base):
    __tablename__ = "announcements"

    id = Column(Integer, primary_key=True, index=True)
    platform_id = Column(Integer, ForeignKey("platforms.id"))
    title = Column(String(255), nullable=False)
    source_url = Column(String(255), nullable=False, unique=True)
    raw_content = Column(Text, nullable=True)
    publish_time = Column(DateTime(timezone=True), nullable=True)
    parsed = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class OfflineModel(Base):
    __tablename__ = "offline_models"
    __table_args__ = (
        UniqueConstraint('platform_id', 'model_name', 'offline_date', name='uix_platform_model_date'),
    )

    id = Column(Integer, primary_key=True, index=True)
    announcement_id = Column(Integer, ForeignKey("announcements.id"), nullable=True)
    platform_id = Column(Integer, ForeignKey("platforms.id"), nullable=False)
    model_name = Column(String(100), nullable=False)
    offline_date = Column(String(50), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
