"""
Database Models for KarmaScout
Implements PostgreSQL + pgvector integration with SQLAlchemy
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey, Table, JSON, LargeBinary
from sqlalchemy.dialects.postgresql import ARRAY, UUID, BYTEA
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.sql import expression

# Base class for all models
Base = declarative_base()

# Association table for many-to-many relationships
user_lead_association = Table(
    'user_lead_association', Base.metadata,
    Column('user_id', UUID, ForeignKey('users.id'), primary_key=True),
    Column('lead_id', UUID, ForeignKey('leads.id'), primary_key=True),
    Column('created_at', DateTime, default=datetime.utcnow),
    Column('updated_at', DateTime, default=datetime.utcnow, onupdate=datetime.utcnow),
)

class User(Base):
    __tablename__ = 'users'
    
    id = Column(UUID, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    full_name = Column(String(200))
    bio = Column(Text)
    avatar_url = Column(String(500))
    
    # Authentication fields
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    email_verified = Column(Boolean, default=False)
    
    # Vector embeddings for similarity search
    # embedding = Column(ARRAY(Float), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    leads = relationship('Lead', secondary=user_lead_association, back_populates='users')
    settings = relationship('UserSettings', back_populates='user', uselist=False)
    activities = relationship('UserActivity', back_populates='user')
    
    def to_dict(self):
        return {
            'id': str(self.id),
            'email': self.email,
            'username': self.username,
            'full_name': self.full_name,
            'bio': self.bio,
            'avatar_url': self.avatar_url,
            'is_active': self.is_active,
            'is_superuser': self.is_superuser,
            'email_verified': self.email_verified,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class Lead(Base):
    __tablename__ = 'leads'
    
    id = Column(UUID, primary_key=True, index=True)
    title = Column(String(500), nullable=False, index=True)
    description = Column(Text)
    content = Column(Text)
    url = Column(String(1000))
    source = Column(String(100), index=True)  # reddit, hackernews, rss, etc.
    source_id = Column(String(200), index=True)  # Unique ID from source
    
    # Vector embeddings for similarity search
    # embedding = Column(ARRAY(Float), nullable=True)
    
    # Lead metadata
    author = Column(String(200))
    author_url = Column(String(1000))
    published_at = Column(DateTime)
    score = Column(Float, default=0.0)
    
    # Lead type and status
    lead_type = Column(String(50), default='post')  # post, comment, article, etc.
    status = Column(String(20), default='active')  # active, archived, spam
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    users = relationship('User', secondary=user_lead_association, back_populates='leads')
    tags = relationship('Tag', secondary='lead_tags', back_populates='leads')
    activities = relationship('LeadActivity', back_populates='lead')
    
    def to_dict(self):
        return {
            'id': str(self.id),
            'title': self.title,
            'description': self.description,
            'content': self.content,
            'url': self.url,
            'source': self.source,
            'source_id': self.source_id,
            'author': self.author,
            'author_url': self.author_url,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'score': self.score,
            'lead_type': self.lead_type,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class UserSettings(Base):
    __tablename__ = 'user_settings'
    
    id = Column(UUID, primary_key=True, index=True)
    user_id = Column(UUID, ForeignKey('users.id'), unique=True, nullable=False, index=True)
    
    # Notification preferences
    notifications_enabled = Column(Boolean, default=True)
    email_notifications = Column(Boolean, default=True)
    push_notifications = Column(Boolean, default=False)
    
    # Content preferences
    preferred_sources = Column(ARRAY(String), default=list)
    blocked_sources = Column(ARRAY(String), default=list)
    min_score_threshold = Column(Float, default=0.0)
    
    # AI/ML preferences
    embedding_enabled = Column(Boolean, default=True)
    similarity_threshold = Column(Float, default=0.7)
    
    # UI preferences
    theme = Column(String(50), default='light')
    language = Column(String(10), default='en')
    timezone = Column(String(50), default='UTC')
    
    # Created/Updated timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship('User', back_populates='settings')
    
    def to_dict(self):
        return {
            'id': str(self.id),
            'user_id': str(self.user_id),
            'notifications_enabled': self.notifications_enabled,
            'email_notifications': self.email_notifications,
            'push_notifications': self.push_notifications,
            'preferred_sources': self.preferred_sources,
            'blocked_sources': self.blocked_sources,
            'min_score_threshold': self.min_score_threshold,
            'embedding_enabled': self.embedding_enabled,
            'similarity_threshold': self.similarity_threshold,
            'theme': self.theme,
            'language': self.language,
            'timezone': self.timezone,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class Tag(Base):
    __tablename__ = 'tags'
    
    id = Column(UUID, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    description = Column(Text)
    color = Column(String(20))
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    leads = relationship('Lead', secondary='lead_tags', back_populates='tags')
    
    def to_dict(self):
        return {
            'id': str(self.id),
            'name': self.name,
            'description': self.description,
            'color': self.color,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

# Association table for lead tags
lead_tags = Table(
    'lead_tags', Base.metadata,
    Column('lead_id', UUID, ForeignKey('leads.id'), primary_key=True),
    Column('tag_id', UUID, ForeignKey('tags.id'), primary_key=True),
    Column('created_at', DateTime, default=datetime.utcnow),
)

class UserActivity(Base):
    __tablename__ = 'user_activities'
    
    id = Column(UUID, primary_key=True, index=True)
    user_id = Column(UUID, ForeignKey('users.id'), nullable=False, index=True)
    action = Column(String(100), nullable=False)
    entity_type = Column(String(50))
    entity_id = Column(UUID)
    meta_data = Column(JSON)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship('User', back_populates='activities')
    
    def to_dict(self):
        return {
            'id': str(self.id),
            'user_id': str(self.user_id),
            'action': self.action,
            'entity_type': self.entity_type,
            'entity_id': str(self.entity_id) if self.entity_id else None,
            'metadata': self.meta_data,
            'created_at': self.created_at.isoformat()
        }

class LeadActivity(Base):
    __tablename__ = 'lead_activities'
    
    id = Column(UUID, primary_key=True, index=True)
    lead_id = Column(UUID, ForeignKey('leads.id'), nullable=False, index=True)
    user_id = Column(UUID, ForeignKey('users.id'), index=True)
    action = Column(String(100), nullable=False)
    meta_data = Column(JSON)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    lead = relationship('Lead', back_populates='activities')
    user = relationship('User')
    
    def to_dict(self):
        return {
            'id': str(self.id),
            'lead_id': str(self.lead_id),
            'user_id': str(self.user_id) if self.user_id else None,
            'action': self.action,
            'metadata': self.meta_data,
            'created_at': self.created_at.isoformat()
        }

class DatabaseStats(Base):
    __tablename__ = 'database_stats'
    
    id = Column(UUID, primary_key=True, index=True)
    stat_type = Column(String(50), nullable=False, index=True)
    value = Column(JSON)
    description = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': str(self.id),
            'stat_type': self.stat_type,
            'value': self.value,
            'description': self.description,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class UserRedditOAuth(Base):
    __tablename__ = 'user_reddit_oauth'
    
    user_id = Column(UUID, ForeignKey('users.id'), primary_key=True)
    access_token = Column(Text, nullable=False)
    refresh_token = Column(Text, nullable=False)
    expires_at = Column(DateTime)
    scope = Column(String(255))
    
    # Relationships
    user = relationship('User', backref='reddit_oauth')
    
    def to_dict(self):
        return {
            'user_id': str(self.user_id),
            'scope': self.scope,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None
            # Do not export sensitive tokens
        }

class ActiveMonitor(Base):
    __tablename__ = 'active_monitors'
    
    id = Column(UUID, primary_key=True, index=True)
    subreddit = Column(String(255), nullable=False, index=True)
    last_processed_id = Column(String(50))
    interval_seconds = Column(Integer, default=300)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': str(self.id),
            'subreddit': self.subreddit,
            'last_processed_id': self.last_processed_id,
            'interval_seconds': self.interval_seconds,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class SystemLog(Base):
    __tablename__ = 'system_logs'
    
    id = Column(UUID, primary_key=True, index=True)
    level = Column(String(20), default='INFO')
    message = Column(Text, nullable=False)
    module = Column(String(100))
    function = Column(String(100))
    error_details = Column(JSON)
    traceback = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            'id': str(self.id),
            'level': self.level,
            'message': self.message,
            'module': self.module,
            'function': self.function,
            'error_details': self.error_details,
            'traceback': self.traceback,
            'created_at': self.created_at.isoformat()
        }