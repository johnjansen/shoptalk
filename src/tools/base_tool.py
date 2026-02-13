"""Base tool interface for agent tools."""
from abc import ABC, abstractmethod
from typing import Any
from pydantic import BaseModel


class BaseTool(ABC):
    """Abstract base class for agent tools."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Tool name identifier."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Description of what the tool does (used by agent for selection)."""
        pass

    @abstractmethod
    def execute(self, **kwargs: Any) -> BaseModel:
        """Execute the tool with given parameters.

        Args:
            **kwargs: Tool-specific parameters

        Returns:
            Pydantic model with execution result
        """
        pass
