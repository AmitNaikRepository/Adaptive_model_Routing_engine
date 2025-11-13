"""
Model client for interacting with Groq API.
Handles API calls, retries, and response processing.
"""
import asyncio
import hashlib
import json
from typing import Dict, Optional, Tuple
from datetime import datetime
import logging

import openai
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

from app.core.config import settings
from app.services.complexity_analyzer import ModelChoice

logger = logging.getLogger(__name__)


class ModelClient:
    """Client for interacting with Groq AI models."""

    def __init__(self):
        """Initialize Groq client."""
        # Groq uses OpenAI-compatible API
        self.client = openai.AsyncOpenAI(
            api_key=settings.groq_api_key,
            base_url="https://api.groq.com/openai/v1"
        )

        # Model name mappings (Groq model names)
        self.model_names = {
            ModelChoice.MIXTRAL: "mixtral-8x7b-32768",
            ModelChoice.LLAMA_70B: "llama-3.1-70b-versatile",
            ModelChoice.LLAMA_8B: "llama-3.1-8b-instant",
        }

        # Cost per 1K tokens
        self.costs = {
            ModelChoice.MIXTRAL: {
                "input": settings.cost_mixtral_input,
                "output": settings.cost_mixtral_output,
            },
            ModelChoice.LLAMA_70B: {
                "input": settings.cost_llama_70b_input,
                "output": settings.cost_llama_70b_output,
            },
            ModelChoice.LLAMA_8B: {
                "input": settings.cost_llama_8b_input,
                "output": settings.cost_llama_8b_output,
            },
        }

    def calculate_cost(
        self, model: ModelChoice, input_tokens: int, output_tokens: int
    ) -> Dict[str, float]:
        """Calculate cost for a model request."""
        costs = self.costs[model]
        input_cost = (input_tokens / 1000) * costs["input"]
        output_cost = (output_tokens / 1000) * costs["output"]
        total_cost = input_cost + output_cost

        return {
            "input_cost": input_cost,
            "output_cost": output_cost,
            "total_cost": total_cost,
        }

    def generate_cache_key(self, query: str, model: ModelChoice) -> str:
        """Generate a cache key for a query."""
        content = f"{query}:{model.value}"
        return hashlib.sha256(content.encode()).hexdigest()

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(openai.APIError),
    )
    async def call_groq(
        self, query: str, model: str
    ) -> Tuple[str, Dict]:
        """Call Groq API with retry logic."""
        try:
            start_time = datetime.utcnow()

            response = await self.client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful AI assistant.",
                    },
                    {"role": "user", "content": query},
                ],
                temperature=0.7,
                max_tokens=2000,
            )

            end_time = datetime.utcnow()
            response_time = (end_time - start_time).total_seconds()

            # Extract response data
            content = response.choices[0].message.content
            input_tokens = response.usage.prompt_tokens
            output_tokens = response.usage.completion_tokens
            total_tokens = response.usage.total_tokens

            metadata = {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens,
                "response_time": response_time,
                "model": model,
            }

            return content, metadata

        except Exception as e:
            logger.error(f"Groq API error: {str(e)}")
            raise

    async def query_model(
        self, query: str, model_choice: ModelChoice, use_fallback: bool = True
    ) -> Dict:
        """
        Query the specified model with fallback support.
        Returns comprehensive response with metadata.
        """
        model_name = self.model_names[model_choice]
        fallback_used = False

        try:
            # Call Groq API
            content, metadata = await self.call_groq(query, model_name)

        except Exception as e:
            logger.error(
                f"Error calling {model_choice.value}: {str(e)}"
            )

            if not use_fallback:
                raise

            # Fallback logic
            fallback_used = True
            if model_choice == ModelChoice.MIXTRAL:
                # Fallback to Llama 70B
                logger.info("Falling back to Llama 70B")
                model_choice = ModelChoice.LLAMA_70B
                model_name = self.model_names[model_choice]
                content, metadata = await self.call_groq(query, model_name)
            elif model_choice == ModelChoice.LLAMA_70B:
                # Fallback to Llama 8B
                logger.info("Falling back to Llama 8B")
                model_choice = ModelChoice.LLAMA_8B
                model_name = self.model_names[model_choice]
                content, metadata = await self.call_groq(query, model_name)
            else:
                # Llama 8B has no fallback
                raise

        # Calculate costs
        cost_data = self.calculate_cost(
            model_choice,
            metadata["input_tokens"],
            metadata["output_tokens"],
        )

        # Prepare complete response
        result = {
            "response": content,
            "model": model_choice.value,
            "fallback_used": fallback_used,
            **metadata,
            **cost_data,
        }

        return result


# Global client instance
model_client = ModelClient()
