"""API routes for the AI Gateway Router."""
from datetime import datetime, date
from typing import Optional
import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_db
from app.services.complexity_analyzer import complexity_analyzer, ModelChoice
from app.services.model_client import model_client
from app.services.cost_tracker import cost_tracker

logger = logging.getLogger(__name__)

router = APIRouter()


# Request/Response Models
class QueryRequest(BaseModel):
    """Request model for query endpoint."""
    query: str = Field(..., description="The query to process", min_length=1)
    force_model: Optional[str] = Field(
        None,
        description="Force a specific model (mixtral-8x7b-32768, llama-3.1-70b-versatile, llama-3.1-8b-instant)",
    )


class QueryResponse(BaseModel):
    """Response model for query endpoint."""
    response: str
    model_used: str
    routing_details: dict
    cost_details: dict
    performance: dict
    cache_hit: bool = False


class AnalyticsResponse(BaseModel):
    """Response model for analytics endpoint."""
    date_range: dict
    summary: dict
    model_distribution: dict
    daily_data: list


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    timestamp: str
    version: str = "1.0.0"


# Endpoints
@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
    }


@router.post("/query", response_model=QueryResponse)
async def process_query(
    request: QueryRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Process a query with intelligent routing.

    The system analyzes the query and routes it to the most appropriate model:
    - Simple queries → Llama 3.1 8B (fast & cheap)
    - Medium complexity → Llama 3.1 70B (balanced)
    - Complex/sensitive → Mixtral 8x7B (premium)
    """
    try:
        logger.info(f"Processing query: {request.query[:100]}...")

        # Analyze query complexity
        if request.force_model:
            # Manual model selection
            try:
                model_choice = ModelChoice(request.force_model)
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid model: {request.force_model}",
                )
            analysis = complexity_analyzer.analyze_query(request.query)
            analysis["selected_model"] = model_choice.value
            analysis["routing_reason"] = "Manually specified"
        else:
            # Automatic routing
            model_choice, analysis = complexity_analyzer.route_to_model(
                request.query
            )

        logger.info(
            f"Routed to {model_choice.value} "
            f"(complexity: {analysis['overall_complexity']:.2f})"
        )

        # Query the model
        result = await model_client.query_model(
            query=request.query,
            model_choice=model_choice,
            use_fallback=True,
        )

        # Generate cache key
        cache_key = model_client.generate_cache_key(
            request.query, model_choice
        )

        # Log to database
        await cost_tracker.log_query(
            db=db,
            query_text=request.query,
            query_hash=cache_key,
            analysis=analysis,
            result=result,
            cache_hit=False,
        )

        # Prepare response
        return {
            "response": result["response"],
            "model_used": result["model"],
            "routing_details": {
                "complexity_score": analysis["overall_complexity"],
                "token_count": analysis["token_count"],
                "is_sensitive": analysis["is_sensitive"],
                "sensitivity_type": analysis["sensitivity_type"],
                "routing_reason": analysis["routing_reason"],
                "fallback_used": result["fallback_used"],
            },
            "cost_details": {
                "input_tokens": result["input_tokens"],
                "output_tokens": result["output_tokens"],
                "total_tokens": result["total_tokens"],
                "input_cost": result["input_cost"],
                "output_cost": result["output_cost"],
                "total_cost": result["total_cost"],
            },
            "performance": {
                "response_time": result["response_time"],
            },
            "cache_hit": False,
        }

    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze", response_model=dict)
async def analyze_query(request: QueryRequest):
    """
    Analyze a query without executing it.
    Returns complexity analysis and recommended model.
    """
    try:
        model_choice, analysis = complexity_analyzer.route_to_model(
            request.query
        )

        return {
            "recommended_model": model_choice.value,
            "analysis": analysis,
        }

    except Exception as e:
        logger.error(f"Error analyzing query: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics", response_model=AnalyticsResponse)
async def get_analytics(
    start_date: Optional[date] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="End date (YYYY-MM-DD)"),
    db: AsyncSession = Depends(get_db),
):
    """
    Get cost analytics and savings data.

    Returns comprehensive analytics including:
    - Total cost and savings
    - Model distribution
    - Daily cost breakdown
    - Savings percentage vs. using premium model for everything
    """
    try:
        analytics = await cost_tracker.get_analytics(
            db=db,
            start_date=start_date,
            end_date=end_date,
        )
        return analytics

    except Exception as e:
        logger.error(f"Error getting analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/summary")
async def get_summary_stats(db: AsyncSession = Depends(get_db)):
    """Get quick summary statistics."""
    try:
        # Get last 7 days analytics
        analytics = await cost_tracker.get_analytics(
            db=db,
            start_date=None,
            end_date=None,
        )

        summary = analytics["summary"]
        distribution = analytics["model_distribution"]

        return {
            "total_queries": summary["total_queries"],
            "total_cost": f"${summary['total_cost']:.4f}",
            "estimated_premium_cost": f"${summary['estimated_premium_cost']:.4f}",
            "total_savings": f"${summary['total_savings']:.4f}",
            "savings_percentage": f"{summary['savings_percentage']:.1f}%",
            "model_usage": {
                "llama_8b": f"{distribution['llama_8b']['percentage']:.1f}%",
                "llama_70b": f"{distribution['llama_70b']['percentage']:.1f}%",
                "mixtral": f"{distribution['mixtral']['percentage']:.1f}%",
            },
        }

    except Exception as e:
        logger.error(f"Error getting summary stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
