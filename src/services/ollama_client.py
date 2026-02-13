"""Ollama client wrapper for LLM interactions."""
from typing import Optional
import ollama
from pydantic import BaseModel, Field


class OllamaResponse(BaseModel):
    """Response from Ollama LLM."""
    content: str = Field(description="Generated text response")
    model: str = Field(description="Model used for generation")
    done: bool = Field(description="Whether generation completed")


class OllamaClient:
    """Wrapper for ollama-python library to handle LLM calls."""

    def __init__(self, model_name: str = "llama2", temperature: float = 0.7):
        """Initialize Ollama client.

        Args:
            model_name: Name of Ollama model to use
            temperature: LLM sampling temperature (0.0-2.0)
        """
        self.model_name = model_name
        self.temperature = temperature

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 1000
    ) -> OllamaResponse:
        """Generate a response from the LLM.

        Args:
            prompt: User message/prompt
            system_prompt: Optional system instruction
            max_tokens: Maximum tokens to generate

        Returns:
            OllamaResponse with generated content
        """
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        messages.append({"role": "user", "content": prompt})

        response = ollama.chat(
            model=self.model_name,
            messages=messages,
            options={
                "temperature": self.temperature,
                "num_predict": max_tokens
            }
        )

        return OllamaResponse(
            content=response["message"]["content"],
            model=response["model"],
            done=response["done"]
        )

    def chat(
        self,
        messages: list[dict[str, str]],
        max_tokens: int = 1000
    ) -> OllamaResponse:
        """Send a chat conversation to the LLM.

        Args:
            messages: List of message dicts with 'role' and 'content'
            max_tokens: Maximum tokens to generate

        Returns:
            OllamaResponse with generated content
        """
        response = ollama.chat(
            model=self.model_name,
            messages=messages,
            options={
                "temperature": self.temperature,
                "num_predict": max_tokens
            }
        )

        return OllamaResponse(
            content=response["message"]["content"],
            model=response["model"],
            done=response["done"]
        )
