"""
DummyModel: Baseline model using simple heuristics.

This model provides a baseline for comparison with ML models. It uses
simple random or heuristic decisions with no learning capability.
Deterministic behavior is ensured through seed control.
"""

import numpy as np
import logging
from typing import Dict, Any, Optional, Union
from .base import BaseModel

# Configure logger
logger = logging.getLogger(__name__)


class DummyModel(BaseModel):
    """
    Baseline model using random decisions with configurable noise.
    
    This model serves as a simple baseline to compare against ML models.
    It makes decisions based on random perturbations with no learning.
    """
    
    def __init__(self, noise_scale: float = 0.1, seed: int = 42):
        """
        Initialize the DummyModel.
        
        Args:
            noise_scale: Standard deviation of the random noise to add.
            seed: Random seed for reproducibility.
        """
        self.noise_scale = noise_scale
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        
        logger.info(f"DummyModel initialized with noise_scale={noise_scale}, seed={seed}")
    
    def predict(self, state: Dict[str, Union[str, float, int]], context: Dict[str, Union[int, Dict[str, Union[float, int, str]]]]) -> Dict[str, float]:
        """
        Generate a random prediction with Gaussian noise.
        
        This baseline model simply adds random noise to the current state
        to simulate decision-making. The behavior is deterministic given
        the same random seed.
        
        Args:
            state: Current system state (e.g., {'value': 0.5, 'entity_id': 'A'})
            context: Additional context from data (e.g., features)
        
        Returns:
            Dictionary with 'action' and 'outcome' keys.
        """
        # Extract current value from state, default to 0 if not present
        current_value: float = float(state.get('value', 0.0))
        
        # Generate random action (Gaussian noise)
        action = self.rng.normal(0, self.noise_scale)
        
        # Simple heuristic: outcome is current value plus action
        outcome = current_value + action
        
        logger.debug(
            f"DummyModel predict: state_value={current_value:.4f}, "
            f"action={action:.4f}, outcome={outcome:.4f}"
        )
        
        return {
            'action': action,
            'outcome': outcome
        }
    
    def reset_rng(self, seed: Optional[int] = None) -> None:
        """
        Reset the random number generator.
        
        Args:
            seed: New random seed. If None, uses the original seed.
        """
        seed_to_use = seed if seed is not None else self.seed
        self.rng = np.random.default_rng(seed_to_use)
        logger.debug(f"RNG reset with seed={seed_to_use}")
