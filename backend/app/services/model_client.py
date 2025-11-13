"""
Model client for interacting with OpenAI and Anthropic APIs.
Handles API calls, retries, and response processing.
"""
import asyncio
import hashlib
import json
from typing import Dict, Optional, Tuple
from datetime import datetime
import logging

import openai
import anthropic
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
    """Client for interacting with AI models."""

    def __init__(self):
        """Initialize model clients."""
        self.openai_client = openai.AsyncOpenAI(api_key=settings.openai_api_key)
        self.anthropic_client = anthropic.AsyncAnthropic(
            api_key=settings.anthropic_api_key
        )

        # Model name mappings
        self.model_names = {
            ModelChoice.GPT4: "gpt-4-turbo-preview",
            ModelChoice.SONNET: "claude-3-5-sonnet-20241022",
            ModelChoice.HAIKU: "claude-3-5-haiku-20241022",
        }

        # Cost per 1K tokens
        self.costs = {
            ModelChoice.GPT4: {
                "input": settings.cost_gpt4_input,
                "output": settings.cost_gpt4_output,
            },
            ModelChoice.SONNET: {
                "input": settings.cost_sonnet_input,
                "output": settings.cost_sonnet_output,
            },
            ModelChoice.HAIKU: {
                "input": settings.cost_haiku_input,
                "output": settings.cost_haiku_output,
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
        retry=retry_if_exception_type((openai.APIError, anthropic.APIError)),
    )
    async def call_openai(
        self, query: str, model: str = "gpt-4-turbo-preview"
    ) -> Tuple[str, Dict]:
        """Call OpenAI API with retry logic."""
        try:
            start_time = datetime.utcnow()

            response = await self.openai_client.chat.completions.create(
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
            logger.error(f"OpenAI API error: {str(e)}")
            raise

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(anthropic.APIError),
    )
    async def call_anthropic(
        self, query: str, model: str = "claude-3-5-sonnet-20241022"
    ) -> Tuple[str, Dict]:
        """Call Anthropic API with retry logic."""
        try:
            start_time = datetime.utcnow()

            response = await self.anthropic_client.messages.create(
                model=model,
                max_tokens=2000,
                temperature=0.7,
                messages=[{"role": "user", "content": query}],
            )

            end_time = datetime.utcnow()
            response_time = (end_time - start_time).total_seconds()

            # Extract response data
            content = response.content[0].text
            input_tokens = response.usage.input_tokens
            output_tokens = response.usage.output_tokens
            total_tokens = input_tokens + output_tokens

            metadata = {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens,
                "response_time": response_time,
                "model": model,
            }

            return content, metadata

        except Exception as e:
            logger.error(f"Anthropic API error: {str(e)}")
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
            # Call appropriate API
            if model_choice == ModelChoice.GPT4:
                content, metadata = await self.call_openai(query, model_name)
            else:
                content, metadata = await self.call_anthropic(query, model_name)

        except Exception as e:
            logger.error(
                f"Error calling {model_choice.value}: {str(e)}"
            )

            if not use_fallback:
                raise

            # Fallback logic
            fallback_used = True
            if model_choice == ModelChoice.GPT4:
                # Fallback to Sonnet
                logger.info("Falling back to Claude Sonnet")
                model_choice = ModelChoice.SONNET
                model_name = self.model_names[model_choice]
                content, metadata = await self.call_anthropic(query, model_name)
            elif model_choice == ModelChoice.SONNET:
                # Fallback to Haiku
                logger.info("Falling back to Claude Haiku")
                model_choice = ModelChoice.HAIKU
                model_name = self.model_names[model_choice]
                content, metadata = await self.call_anthropic(query, model_name)
            else:
                # Haiku has no fallback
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
