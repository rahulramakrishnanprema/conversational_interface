"""
Universal LLM Service - Multi-Provider Support
Supports: OpenAI, Google Gemini, Groq, Anthropic Claude, OpenRouter, Local LLMs (Ollama, LM Studio)

Auto-detects provider format from API URL and adapts request/response accordingly.
"""

import logging
import asyncio
import httpx
import json
from typing import Tuple, Optional, Dict, Any

logger = logging.getLogger(__name__)


class UniversalLLMService:
    """
    Universal LLM service that works with ANY provider

    Supported Providers:
    - OpenAI (GPT-4, GPT-3.5, etc.)
    - Google Gemini (Gemini Pro, Gemini Flash)
    - Groq (Mixtral, Llama, Gemma)
    - Anthropic Claude (Claude 3.5 Sonnet, Opus, Haiku)
    - OpenRouter (100+ models from various providers)
    - Local LLMs (Ollama, LM Studio, Text Generation WebUI)
    """

    def __init__(
        self,
        api_key: str,
        api_url: str,
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 2048
    ):
        """
        Initialize universal LLM service

        Args:
            api_key: API key for the provider
            api_url: API endpoint URL (auto-detects provider)
            model: Model name
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens to generate
        """
        if not api_key:
            raise ValueError("LLM_API_KEY not provided")
        if not api_url:
            raise ValueError("LLM_API_URL not provided")
        if not model:
            raise ValueError("LLM_MODEL not provided")

        self.api_key = api_key
        self.api_url = api_url
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

        # Detect provider from URL
        self.provider = self._detect_provider(api_url)
        logger.info(f"Initialized LLM service: {self.provider} - {model}")

    def _detect_provider(self, url: str) -> str:
        """Detect provider from API URL"""
        url_lower = url.lower()

        if "generativelanguage.googleapis.com" in url_lower:
            return "gemini"
        elif "anthropic.com" in url_lower:
            return "anthropic"
        elif "groq.com" in url_lower:
            return "groq"
        elif "openrouter.ai" in url_lower:
            return "openrouter"
        elif "openai.com" in url_lower:
            return "openai"
        elif "localhost" in url_lower or "127.0.0.1" in url_lower:
            return "local"
        else:
            # Default to OpenAI-compatible format
            return "openai-compatible"

    async def call(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> Tuple[str, int]:
        """
        Universal LLM call that works with any provider

        Args:
            prompt: The prompt text
            temperature: Override temperature
            max_tokens: Override max_tokens
            **kwargs: Additional provider-specific parameters

        Returns:
            Tuple of (response_content, tokens_used)
        """
        temp = temperature if temperature is not None else self.temperature
        tokens = max_tokens if max_tokens is not None else self.max_tokens

        # Build request based on provider
        if self.provider == "gemini":
            return await self._call_gemini(prompt, temp, tokens)
        elif self.provider == "anthropic":
            return await self._call_anthropic(prompt, temp, tokens)
        else:
            # OpenAI-compatible (OpenAI, Groq, OpenRouter, Local LLMs)
            return await self._call_openai_compatible(prompt, temp, tokens)

    async def _call_openai_compatible(
        self,
        prompt: str,
        temperature: float,
        max_tokens: int
    ) -> Tuple[str, int]:
        """
        OpenAI-compatible API call
        Works with: OpenAI, Groq, OpenRouter, Ollama, LM Studio
        """
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        # OpenRouter-specific headers
        if self.provider == "openrouter":
            headers["HTTP-Referer"] = "https://github.com/aristotle-ai"
            headers["X-Title"] = "Aristotle-I"

        data = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        async with httpx.AsyncClient(timeout=180.0) as client:
            try:
                response = await client.post(
                    self.api_url,
                    headers=headers,
                    json=data
                )
                response.raise_for_status()
                result = response.json()

                # Extract content and tokens
                content = result["choices"][0]["message"]["content"]
                tokens_used = result.get("usage", {}).get("total_tokens", 0)

                return content, tokens_used

            except httpx.HTTPStatusError as e:
                logger.error(f"HTTP Error: {e.response.status_code} - {e.response.text}")
                raise Exception(f"LLM API error: {e.response.status_code}")
            except Exception as e:
                logger.error(f"LLM call failed: {e}")
                raise Exception(f"LLM call error: {str(e)}")

    async def _call_gemini(
        self,
        prompt: str,
        temperature: float,
        max_tokens: int
    ) -> Tuple[str, int]:
        """
        Google Gemini API call
        """
        # Replace {model} placeholder in URL
        api_url = self.api_url.replace("{model}", self.model)

        # Gemini uses API key in URL
        if "?" in api_url:
            api_url += f"&key={self.api_key}"
        else:
            api_url += f"?key={self.api_key}"

        headers = {"Content-Type": "application/json"}

        data = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens
            }
        }

        async with httpx.AsyncClient(timeout=180.0) as client:
            try:
                response = await client.post(api_url, headers=headers, json=data)
                response.raise_for_status()
                result = response.json()

                # Extract content and tokens
                content = result["candidates"][0]["content"]["parts"][0]["text"]
                tokens_used = result.get("usageMetadata", {}).get("totalTokenCount", 0)

                return content, tokens_used

            except httpx.HTTPStatusError as e:
                logger.error(f"Gemini HTTP Error: {e.response.status_code} - {e.response.text}")
                raise Exception(f"Gemini API error: {e.response.status_code}")
            except Exception as e:
                logger.error(f"Gemini call failed: {e}")
                raise Exception(f"Gemini call error: {str(e)}")

    async def _call_anthropic(
        self,
        prompt: str,
        temperature: float,
        max_tokens: int
    ) -> Tuple[str, int]:
        """
        Anthropic Claude API call
        """
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01"
        }

        data = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        async with httpx.AsyncClient(timeout=180.0) as client:
            try:
                response = await client.post(
                    self.api_url,
                    headers=headers,
                    json=data
                )
                response.raise_for_status()
                result = response.json()

                # Extract content and tokens
                content = result["content"][0]["text"]
                tokens_used = result.get("usage", {}).get("input_tokens", 0) + \
                             result.get("usage", {}).get("output_tokens", 0)

                return content, tokens_used

            except httpx.HTTPStatusError as e:
                logger.error(f"Claude HTTP Error: {e.response.status_code} - {e.response.text}")
                raise Exception(f"Claude API error: {e.response.status_code}")
            except Exception as e:
                logger.error(f"Claude call failed: {e}")
                raise Exception(f"Claude call error: {str(e)}")

    def _estimate_tokens(self, prompt: str, content: str) -> int:
        """Rough token estimation (4 chars ≈ 1 token)"""
        return (len(prompt) + len(content)) // 4

