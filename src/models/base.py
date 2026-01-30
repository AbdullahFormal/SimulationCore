"""
BaseModel: Abstract interface for all simulation models.

This module defines the contract that all models (dummy or ML) must implement.
Models must provide a predict() method that generates outcomes given state and context.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Union


class BaseModel(ABC):
    """
    Abstract base class for all simulation models.
    
    All models must inherit from this class and implement the predict() method.
    This ensures a consistent interface for the simulation engine.
    """
    
    @abstractmethod
    def predict(self, state: Dict[str, Union[str, float, int]], context: Dict[str, Union[int, Dict[str, Union[float, int, str]]]]) -> Dict[str, float]:
        """
        Generate a prediction given the current state and context.
        
        This method must be implemented by all subclasses. It takes the current
        system state and additional context, then returns a prediction containing
        the action to take and the expected outcome.
        
        Args:
            state: Dictionary containing the current system state.
                   May include keys like 'value', 'entity_id', 'time_step', etc.
            context: Dictionary with additional contextual information from data.
                    May include features, historical values, etc.
        
        Returns:
            Dictionary with at least two keys:
                - 'action': The action/decision made by the model
                - 'outcome': The predicted outcome given the action
        
        Raises:
            NotImplementedError: If the subclass doesn't implement this method.
        """
        pass
    
    def __str__(self) -> str:
        """Return string representation of the model."""
        return f"{self.__class__.__name__}"
