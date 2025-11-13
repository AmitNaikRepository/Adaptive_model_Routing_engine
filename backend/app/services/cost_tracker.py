"""
Cost tracking and analytics service for Groq models.
Handles logging queries and calculating cost savings.
"""
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional
import logging

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import QueryLog, CostSummary
from app.core.config import settings

logger = logging.getLogger(__name__)


class CostTracker:
    """Tracks costs and calculates savings for Groq models."""

    def __init__(self):
        """Initialize cost tracker with Groq model pricing."""
        # Groq model cost mappings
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

        # Premium model baseline pricing (for comparison only)
        self.premium_baseline_input = 0.03  # $30 per 1M tokens
        self.premium_baseline_output = 0.06  # $60 per 1M tokens

    def calculate_premium_baseline_cost(self, input_tokens: int, output_tokens: int) -> float:
        """
        Calculate what this query would cost with a premium model.
        Used only for cost comparison and savings calculation.
        """
        input_cost = (input_tokens / 1000) * self.premium_baseline_input
        output_cost = (input_tokens / 1000) * self.premium_baseline_output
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
            # Calculate baseline cost for comparison
            premium_baseline_cost = self.calculate_premium_baseline_cost(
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

            # Update daily summary
            await self.update_daily_summary(db, log_entry, premium_baseline_cost)

            return log_entry

        except Exception as e:
            logger.error(f"Error logging query: {str(e)}")
            await db.rollback()
            raise

    async def update_daily_summary(
        self, db: AsyncSession, log_entry: QueryLog, premium_baseline_cost: float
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

            # Update model-specific stats for Groq models
            if "mixtral" in log_entry.selected_model:
                summary.mixtral_queries += 1
                summary.mixtral_cost += log_entry.total_cost
            elif "70b" in log_entry.selected_model or "llama-3.1-70b" in log_entry.selected_model:
                summary.llama70b_queries += 1
                summary.llama70b_cost += log_entry.total_cost
            elif "8b" in log_entry.selected_model or "llama-3.1-8b" in log_entry.selected_model:
                summary.llama8b_queries += 1
                summary.llama8b_cost += log_entry.total_cost

            # Update totals
            summary.total_queries += 1
            summary.total_cost += log_entry.total_cost
            summary.total_tokens += log_entry.total_tokens
            summary.estimated_premium_cost += premium_baseline_cost

            # Calculate savings
            summary.cost_savings = summary.estimated_premium_cost - summary.total_cost
            if summary.estimated_premium_cost > 0:
                summary.savings_percentage = (
                    summary.cost_savings / summary.estimated_premium_cost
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
            estimated_premium_cost = sum(s.estimated_premium_cost for s in summaries)

            # Model distribution for Groq models
            mixtral_queries = sum(s.mixtral_queries for s in summaries)
            llama70b_queries = sum(s.llama70b_queries for s in summaries)
            llama8b_queries = sum(s.llama8b_queries for s in summaries)

            mixtral_cost = sum(s.mixtral_cost for s in summaries)
            llama70b_cost = sum(s.llama70b_cost for s in summaries)
            llama8b_cost = sum(s.llama8b_cost for s in summaries)

            # Calculate percentages
            savings_percentage = (
                (total_savings / estimated_premium_cost * 100)
                if estimated_premium_cost > 0
                else 0
            )

            # Daily data for charts
            daily_data = [
                {
                    "date": s.date.strftime("%Y-%m-%d"),
                    "total_cost": float(s.total_cost),
                    "estimated_premium_cost": float(s.estimated_premium_cost),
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
                    "estimated_premium_cost": float(estimated_premium_cost),
                    "total_savings": float(total_savings),
                    "savings_percentage": float(savings_percentage),
                },
                "model_distribution": {
                    "mixtral": {
                        "queries": mixtral_queries,
                        "cost": float(mixtral_cost),
                        "percentage": (mixtral_queries / total_queries * 100)
                        if total_queries > 0
                        else 0,
                    },
                    "llama_70b": {
                        "queries": llama70b_queries,
                        "cost": float(llama70b_cost),
                        "percentage": (llama70b_queries / total_queries * 100)
                        if total_queries > 0
                        else 0,
                    },
                    "llama_8b": {
                        "queries": llama8b_queries,
                        "cost": float(llama8b_cost),
                        "percentage": (llama8b_queries / total_queries * 100)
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
