"""Database models for cost tracking and analytics."""
from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Text, Boolean, Index
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

Base = declarative_base()


class QueryLog(Base):
    """Model for logging all API queries and their costs."""

    __tablename__ = "query_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # Query information
    query_text = Column(Text, nullable=False)
    query_hash = Column(String(64), index=True)  # For caching

    # Routing decision
    detected_complexity = Column(Float)
    complexity_score = Column(Float)
    sensitivity_detected = Column(Boolean, default=False)
    sensitivity_type = Column(String(50), nullable=True)

    # Model selection
    selected_model = Column(String(50), index=True)
    fallback_used = Column(Boolean, default=False)

    # Token usage
    input_tokens = Column(Integer)
    output_tokens = Column(Integer)
    total_tokens = Column(Integer)

    # Cost calculation
    input_cost = Column(Float)
    output_cost = Column(Float)
    total_cost = Column(Float, index=True)

    # Performance metrics
    response_time = Column(Float)  # in seconds
    cache_hit = Column(Boolean, default=False)

    # Response metadata
    success = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)

    # Indexes for analytics
    __table_args__ = (
        Index('ix_timestamp_model', 'timestamp', 'selected_model'),
        Index('ix_timestamp_cost', 'timestamp', 'total_cost'),
    )

    def __repr__(self):
        return f"<QueryLog(id={self.id}, model={self.selected_model}, cost=${self.total_cost:.4f})>"


class CostSummary(Base):
    """Aggregated cost summary by day for faster analytics."""

    __tablename__ = "cost_summary"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, index=True, unique=True)

    # Per-model statistics (Groq models only)
    mixtral_queries = Column(Integer, default=0)
    mixtral_cost = Column(Float, default=0.0)
    llama70b_queries = Column(Integer, default=0)
    llama70b_cost = Column(Float, default=0.0)
    llama8b_queries = Column(Integer, default=0)
    llama8b_cost = Column(Float, default=0.0)

    # Total statistics
    total_queries = Column(Integer, default=0)
    total_cost = Column(Float, default=0.0)
    total_tokens = Column(Integer, default=0)

    # Savings calculation (baseline comparison vs premium model)
    estimated_premium_cost = Column(Float, default=0.0)  # Baseline for cost comparison
    cost_savings = Column(Float, default=0.0)
    savings_percentage = Column(Float, default=0.0)

    # Performance
    avg_response_time = Column(Float)
    cache_hit_rate = Column(Float, default=0.0)

    def __repr__(self):
        return f"<CostSummary(date={self.date}, savings={self.savings_percentage:.1f}%)>"


# Database engine and session
engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    future=True,
)

AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db():
    """Dependency for getting database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Initialize database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
