"""
Simulator: Core simulation engine.

This module implements the main simulation loop, managing state transitions
over time and across multiple runs. It orchestrates model predictions and
tracks all transitions for analysis.
"""

import numpy as np
import pandas as pd
import logging
from typing import Dict, Any, List, Union, cast
from dataclasses import dataclass, field
from ..models.base import BaseModel

# Configure logger
logger = logging.getLogger(__name__)


@dataclass
class SimulationResult:
    """
    Container for simulation results.
    
    Attributes:
        transitions: List of all state transitions across all runs
        num_runs: Total number of simulation runs
        num_steps: Number of time steps per run
        config: Configuration used for the simulation
    """
    transitions: List[Dict[str, Any]] = field(default_factory=list)
    num_runs: int = 0
    num_steps: int = 0
    config: Dict[str, Any] = field(default_factory=dict)
    
    def to_dataframe(self) -> pd.DataFrame:
        """Convert transitions to a pandas DataFrame."""
        if not self.transitions:
            return pd.DataFrame()
        return pd.DataFrame(self.transitions)


class Simulator:
    """
    Core simulation engine managing state transitions over time.
    
    This class orchestrates the simulation loop, calling the model at each
    time step and tracking all state transitions. It supports multi-run
    simulations with reproducible random seed control.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Simulator.
        
        Args:
            config: Simulation configuration dictionary with keys:
                   - num_steps: Number of time steps per run
                   - num_runs: Number of simulation runs
                   - random_seed: Seed for reproducibility
        """
        self.num_steps = config.get('num_steps', 100)
        self.num_runs = config.get('num_runs', 1)
        self.random_seed = config.get('random_seed', 42)
        
        # Set global random seed for reproducibility
        np.random.seed(self.random_seed)
        
        logger.info(
            f"Simulator initialized: num_steps={self.num_steps}, "
            f"num_runs={self.num_runs}, seed={self.random_seed}"
        )
    
    def run(self, model: BaseModel, data: pd.DataFrame) -> SimulationResult:
        """
        Execute the simulation.
        
        This method runs the simulation for the configured number of runs
        and steps, calling the model at each time step to generate predictions.
        
        Args:
            model: Model instance implementing BaseModel interface
            data: Historical data to use for context
        
        Returns:
            SimulationResult containing all transitions
        """
        logger.info(f"Starting simulation with model: {model}")
        
        transitions = []
        
        # Run multiple simulations
        for run_id in range(1, self.num_runs + 1):
            logger.debug(f"Starting run {run_id}/{self.num_runs}")
            
            # Initialize state for this run
            state = self._initialize_state(data, run_id)
            
            # Run for specified number of time steps
            for time_step in range(1, self.num_steps + 1):
                # Get context from data
                context = self._get_context(data, time_step)
                
                # Call model to predict
                prediction = model.predict(state, context)
                
                # Extract action and outcome
                action = prediction.get('action', 0.0)
                outcome = prediction.get('outcome', 0.0)
                
                # Log transition
                transition = {
                    'run_id': run_id,
                    'time_step': time_step,
                    'state_value': state.get('value', 0.0),
                    'action': action,
                    'outcome': outcome,
                    'entity_id': state.get('entity_id', 'unknown')
                }
                transitions.append(transition)
                
                # Update state for next step
                state = self._update_state(state, prediction)
            
            if run_id % 100 == 0:
                logger.info(f"Completed {run_id}/{self.num_runs} runs")
        
        logger.info(f"Simulation completed. Total transitions: {len(transitions)}")
        
        # Create result object
        result = SimulationResult(
            transitions=transitions,
            num_runs=self.num_runs,
            num_steps=self.num_steps,
            config={
                'num_steps': self.num_steps,
                'num_runs': self.num_runs,
                'random_seed': self.random_seed,
                'model': str(model)
            }
        )
        
        return result
    
    def _initialize_state(self, data: pd.DataFrame, run_id: int) -> Dict[str, Union[str, float, int]]:
        """
        Initialize the state for a simulation run.
        
        Args:
            data: Historical data
            run_id: Current run identifier
        
        Returns:
            Initial state dictionary
        """
        # Use first data point as reference for initialization
        if not data.empty:
            first_row = data.iloc[0]
            initial_value = first_row.get('outcome', 0.0)
            entity_id = first_row.get('entity_id', 'unknown')
        else:
            initial_value = 0.0
            entity_id = 'unknown'
        
        # Add small random perturbation per run for variance
        perturbation = np.random.normal(0, 0.01)
        
        state = {
            'value': initial_value + perturbation,
            'entity_id': entity_id,
            'run_id': run_id
        }
        
        logger.debug(f"Initialized state for run {run_id}: {state}")
        return state
    
    def _get_context(self, data: pd.DataFrame, time_step: int) -> Dict[str, Union[int, Dict[str, Union[float, int, str]]]]:
        """
        Extract context from historical data for a given time step.
        
        Args:
            data: Historical data
            time_step: Current time step
        
        Returns:
            Context dictionary with relevant features
        """
        # Find data for this time step if available
        time_data = data[data['time_step'] == time_step]
        
        if not time_data.empty:
            row = time_data.iloc[0]
            context = {
                'time_step': time_step,
                'features': {
                    col: row[col] for col in data.columns 
                    if col.startswith('feature_')
                }
            }
        else:
            context = {
                'time_step': time_step,
                'features': {}
            }
        
        return context
    
    def _update_state(self, state: Dict[str, Union[str, float, int]], prediction: Dict[str, float]) -> Dict[str, Union[str, float, int]]:
        """
        Update state based on model prediction.
        
        Args:
            state: Current state
            prediction: Model prediction with 'outcome'
        
        Returns:
            Updated state dictionary
        """
        new_state = state.copy()
        new_state['value'] = prediction.get('outcome', state.get('value', 0.0))
        return new_state
