"""
Cost tracking and analytics service.
Handles logging queries and calculating cost savings.
"""
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional
import logging

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import QueryLog, CostSummary
from app.services.complexity_analyzer import ModelChoice
from app.core.config import settings

logger = logging.getLogger(__name__)


class CostTracker:
    """Tracks costs and calculates savings."""

    def __init__(self):
        """Initialize cost tracker."""
        # Cost mappings for calculations
        self.costs = {
            "mixtral-8x7b-32768": {
                "input": settings.cost_mixtral_input,
                "output": settings.cost_mixtral_output,
            },
            "llama-3.1-70b-versatile": {
                "input": settings.cost_llama_70b_input,
                "output": settings.cost_llama_70b_output,
            },
            "llama-3.1-8b-instant": {
                "input": settings.cost_llama_8b_input,
                "output": settings.cost_llama_8b_output,
            },
        }

    def calculate_gpt4_cost(self, input_tokens: int, output_tokens: int) -> float:
        """
        Calculate what this query would cost with GPT-4.
        Used as a baseline for cost comparison (hypothetical premium model).
        """
        # Using GPT-4 pricing as baseline for comparison
        gpt4_input_cost = 0.03  # $0.03 per 1K input tokens
        gpt4_output_cost = 0.06  # $0.06 per 1K output tokens
        input_cost = (input_tokens / 1000) * gpt4_input_cost
        output_cost = (output_tokens / 1000) * gpt4_output_cost
        return input_cost + output_cost

    async def log_query(
        self,
        db: AsyncSession,
        query_text: str,
        query_hash: str,
        analysis: Dict,
        result: Dict,
        cache_hit: bool = False,
    ) -> QueryLog:
        """Log a query to the database."""
        try:
            # Calculate what GPT-4 would have cost (for savings comparison)
            gpt4_cost = self.calculate_gpt4_cost(
                result["input_tokens"],
                result["output_tokens"],
            )

            # Create log entry
            log_entry = QueryLog(
                timestamp=datetime.utcnow(),
                query_text=query_text,
                query_hash=query_hash,
                detected_complexity=analysis.get("overall_complexity", 0),
                complexity_score=analysis.get("complexity_score", 0),
                sensitivity_detected=analysis.get("is_sensitive", False),
                sensitivity_type=analysis.get("sensitivity_type"),
                selected_model=result["model"],
                fallback_used=result.get("fallback_used", False),
                input_tokens=result["input_tokens"],
                output_tokens=result["output_tokens"],
                total_tokens=result["total_tokens"],
                input_cost=result["input_cost"],
                output_cost=result["output_cost"],
                total_cost=result["total_cost"],
                response_time=result["response_time"],
                cache_hit=cache_hit,
                success=True,
            )

            db.add(log_entry)
            await db.commit()
            await db.refresh(log_entry)

            # Update daily summary asynchronously
            await self.update_daily_summary(db, log_entry, gpt4_cost)

            return log_entry

        except Exception as e:
            logger.error(f"Error logging query: {str(e)}")
            await db.rollback()
            raise

    async def update_daily_summary(
        self, db: AsyncSession, log_entry: QueryLog, gpt4_cost: float
    ):
        """Update or create daily cost summary."""
        try:
            today = datetime.utcnow().date()

            # Get or create summary for today
            stmt = select(CostSummary).where(
                func.date(CostSummary.date) == today
            )
            result = await db.execute(stmt)
            summary = result.scalar_one_or_none()

            if not summary:
                summary = CostSummary(
                    date=datetime.combine(today, datetime.min.time())
                )
                db.add(summary)

            # Update model-specific stats
            # Map Groq models to database fields (reusing existing schema)
            # gpt4 field -> mixtral, sonnet field -> llama-70b, haiku field -> llama-8b
            if "mixtral" in log_entry.selected_model:
                summary.gpt4_queries += 1  # Using gpt4 field for Mixtral (premium)
                summary.gpt4_cost += log_entry.total_cost
            elif "70b" in log_entry.selected_model or "llama-3.1-70b" in log_entry.selected_model:
                summary.sonnet_queries += 1  # Using sonnet field for Llama 70B (medium)
                summary.sonnet_cost += log_entry.total_cost
            elif "8b" in log_entry.selected_model or "llama-3.1-8b" in log_entry.selected_model:
                summary.haiku_queries += 1  # Using haiku field for Llama 8B (fast)
                summary.haiku_cost += log_entry.total_cost

            # Update totals
            summary.total_queries += 1
            summary.total_cost += log_entry.total_cost
            summary.total_tokens += log_entry.total_tokens
            summary.estimated_gpt4_cost += gpt4_cost

            # Calculate savings
            summary.cost_savings = summary.estimated_gpt4_cost - summary.total_cost
            if summary.estimated_gpt4_cost > 0:
                summary.savings_percentage = (
                    summary.cost_savings / summary.estimated_gpt4_cost
                ) * 100

            await db.commit()

        except Exception as e:
            logger.error(f"Error updating daily summary: {str(e)}")
            await db.rollback()

    async def get_analytics(
        self,
        db: AsyncSession,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> Dict:
        """Get cost analytics for a date range."""
        try:
            # Default to last 30 days
            if not end_date:
                end_date = datetime.utcnow().date()
            if not start_date:
                start_date = end_date - timedelta(days=30)

            # Query summaries
            stmt = select(CostSummary).where(
                and_(
                    func.date(CostSummary.date) >= start_date,
                    func.date(CostSummary.date) <= end_date,
                )
            ).order_by(CostSummary.date)

            result = await db.execute(stmt)
            summaries = result.scalars().all()

            # Aggregate data
            total_queries = sum(s.total_queries for s in summaries)
            total_cost = sum(s.total_cost for s in summaries)
            total_savings = sum(s.cost_savings for s in summaries)
            estimated_gpt4_cost = sum(s.estimated_gpt4_cost for s in summaries)

            # Model distribution
            gpt4_queries = sum(s.gpt4_queries for s in summaries)
            sonnet_queries = sum(s.sonnet_queries for s in summaries)
            haiku_queries = sum(s.haiku_queries for s in summaries)

            gpt4_cost = sum(s.gpt4_cost for s in summaries)
            sonnet_cost = sum(s.sonnet_cost for s in summaries)
            haiku_cost = sum(s.haiku_cost for s in summaries)

            # Calculate percentages
            savings_percentage = (
                (total_savings / estimated_gpt4_cost * 100)
                if estimated_gpt4_cost > 0
                else 0
            )

            # Daily data for charts
            daily_data = [
                {
                    "date": s.date.strftime("%Y-%m-%d"),
                    "total_cost": float(s.total_cost),
                    "estimated_gpt4_cost": float(s.estimated_gpt4_cost),
                    "savings": float(s.cost_savings),
                    "queries": s.total_queries,
                }
                for s in summaries
            ]

            return {
                "date_range": {
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat(),
                },
                "summary": {
                    "total_queries": total_queries,
                    "total_cost": float(total_cost),
                    "estimated_gpt4_cost": float(estimated_gpt4_cost),
                    "total_savings": float(total_savings),
                    "savings_percentage": float(savings_percentage),
                },
                "model_distribution": {
                    "mixtral": {
                        "queries": gpt4_queries,  # Using gpt4 field for Mixtral
                        "cost": float(gpt4_cost),
                        "percentage": (gpt4_queries / total_queries * 100)
                        if total_queries > 0
                        else 0,
                    },
                    "llama_70b": {
                        "queries": sonnet_queries,  # Using sonnet field for Llama 70B
                        "cost": float(sonnet_cost),
                        "percentage": (sonnet_queries / total_queries * 100)
                        if total_queries > 0
                        else 0,
                    },
                    "llama_8b": {
                        "queries": haiku_queries,  # Using haiku field for Llama 8B
                        "cost": float(haiku_cost),
                        "percentage": (haiku_queries / total_queries * 100)
                        if total_queries > 0
                        else 0,
                    },
                },
                "daily_data": daily_data,
            }

        except Exception as e:
            logger.error(f"Error getting analytics: {str(e)}")
            raise


# Global tracker instance
cost_tracker = CostTracker()
