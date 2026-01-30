"""
Type definitions for the simulation engine.

This module provides strongly-typed dataclasses for all configuration,
state, context, and prediction objects used throughout the system.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Union
from pathlib import Path


@dataclass
class SimulationConfig:
    """Configuration for simulation parameters."""
    num_steps: int
    num_runs: int
    random_seed: int


@dataclass
class ModelParameters:
    """Base class for model parameters."""
    pass


@dataclass
class DummyModelParameters(ModelParameters):
    """Parameters for dummy model."""
    noise_scale: float = 0.1


@dataclass
class MLModelParameters(ModelParameters):
    """Parameters for ML model."""
    model_path: str
    framework: str = 'pytorch'


@dataclass
class ModelConfig:
    """Configuration for model."""
    type: str
    parameters: Union[DummyModelParameters, MLModelParameters, Dict[str, Union[str, float, int]]]


@dataclass
class MetricsConfig:
    """Configuration for metrics computation."""
    aggregate: List[str] = field(default_factory=lambda: ['mean', 'std', 'percentiles'])


@dataclass
class OutputConfig:
    """Configuration for output files."""
    results_path: str
    metrics_path: str


@dataclass
class Config:
    """Complete simulation configuration."""
    simulation: SimulationConfig
    model: ModelConfig
    metrics: MetricsConfig
    output: OutputConfig


@dataclass
class State:
    """System state at a point in time."""
    value: float
    entity_id: str
    run_id: int


@dataclass
class Context:
    """Contextual information for a prediction."""
    time_step: int
    features: Dict[str, Union[float, int, str]] = field(default_factory=dict)


@dataclass
class Prediction:
    """Model prediction output."""
    action: float
    outcome: float


def state_to_dict(state: State) -> Dict[str, Union[float, str, int]]:
    """Convert State to dictionary for backward compatibility."""
    return {
        'value': state.value,
        'entity_id': state.entity_id,
        'run_id': state.run_id
    }


def dict_to_state(d: Dict[str, Union[float, str, int]]) -> State:
    """Convert dictionary to State."""
    return State(
        value=float(d.get('value', 0.0)),
        entity_id=str(d.get('entity_id', 'unknown')),
        run_id=int(d.get('run_id', 0))
    )


def context_to_dict(context: Context) -> Dict[str, Union[int, Dict[str, Union[float, int, str]]]]:
    """Convert Context to dictionary for backward compatibility."""
    return {
        'time_step': context.time_step,
        'features': context.features
    }


def dict_to_context(d: Dict[str, Union[int, Dict[str, Union[float, int, str]]]]) -> Context:
    """Convert dictionary to Context."""
    time_step_value: Union[int, Dict[str, Union[float, int, str]]] = d.get('time_step', 0)
    features_value: Union[int, Dict[str, Union[float, int, str]]] = d.get('features', {})
    
    return Context(
        time_step=int(time_step_value) if isinstance(time_step_value, int) else 0,
        features=dict(features_value) if isinstance(features_value, dict) else {}  # type: ignore[arg-type]
    )


def prediction_to_dict(prediction: Prediction) -> Dict[str, float]:
    """Convert Prediction to dictionary for backward compatibility."""
    return {
        'action': prediction.action,
        'outcome': prediction.outcome
    }


def dict_to_prediction(d: Dict[str, float]) -> Prediction:
    """Convert dictionary to Prediction."""
    return Prediction(
        action=float(d.get('action', 0.0)),
        outcome=float(d.get('outcome', 0.0))
    )
