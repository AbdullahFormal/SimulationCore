"""
Unit tests for Simulator.

Tests simulation loop, state management, and reproducibility.
"""

import pytest
import pandas as pd
import sys
from pathlib import Path

from src.core.simulator import Simulator, SimulationResult
from src.models.dummy import DummyModel


class TestSimulator:
    """Test suite for Simulator class."""
    
    def test_initialization(self):
        """Test Simulator initialization."""
        config = {
            'num_steps': 10,
            'num_runs': 5,
            'random_seed': 42
        }
        
        simulator = Simulator(config)
        
        assert simulator.num_steps == 10
        assert simulator.num_runs == 5
        assert simulator.random_seed == 42
    
    def test_run_produces_results(self):
        """Test that simulation run produces results."""
        config = {
            'num_steps': 10,
            'num_runs': 5,
            'random_seed': 42
        }
        
        simulator = Simulator(config)
        model = DummyModel(noise_scale=0.1, seed=42)
        
        # Create dummy data
        data = pd.DataFrame({
            'time_step': [1, 2, 3],
            'entity_id': ['A', 'A', 'A'],
            'outcome': [0.8, 0.9, 0.85]
        })
        
        result = simulator.run(model, data)
        
        assert isinstance(result, SimulationResult)
        assert result.num_runs == 5
        assert result.num_steps == 10
        assert len(result.transitions) == 50  # 5 runs * 10 steps
    
    def test_reproducibility_with_same_seed(self):
        """Test that same seed produces identical results."""
        config = {
            'num_steps': 10,
            'num_runs': 5,
            'random_seed': 42
        }
        
        data = pd.DataFrame({
            'time_step': [1, 2, 3],
            'entity_id': ['A', 'A', 'A'],
            'outcome': [0.8, 0.9, 0.85]
        })
        
        # Run simulation twice with same seed
        simulator1 = Simulator(config)
        model1 = DummyModel(noise_scale=0.1, seed=42)
        result1 = simulator1.run(model1, data)
        
        simulator2 = Simulator(config)
        model2 = DummyModel(noise_scale=0.1, seed=42)
        result2 = simulator2.run(model2, data)
        
        # Convert to DataFrames for comparison
        df1 = result1.to_dataframe()
        df2 = result2.to_dataframe()
        
        # Check that outcomes are identical
        assert df1['outcome'].tolist() == df2['outcome'].tolist()
    
    def test_different_seeds_produce_different_results(self):
        """Test that different seeds produce different results."""
        data = pd.DataFrame({
            'time_step': [1, 2, 3],
            'entity_id': ['A', 'A', 'A'],
            'outcome': [0.8, 0.9, 0.85]
        })
        
        # Run with seed 42
        config1 = {'num_steps': 10, 'num_runs': 5, 'random_seed': 42}
        simulator1 = Simulator(config1)
        model1 = DummyModel(noise_scale=0.1, seed=42)
        result1 = simulator1.run(model1, data)
        
        # Run with seed 123
        config2 = {'num_steps': 10, 'num_runs': 5, 'random_seed': 123}
        simulator2 = Simulator(config2)
        model2 = DummyModel(noise_scale=0.1, seed=123)
        result2 = simulator2.run(model2, data)
        
        # Convert to DataFrames
        df1 = result1.to_dataframe()
        df2 = result2.to_dataframe()
        
        # Outcomes should be different
        assert df1['outcome'].tolist() != df2['outcome'].tolist()
    
    def test_simulation_result_to_dataframe(self):
        """Test SimulationResult to_dataframe conversion."""
        config = {'num_steps': 5, 'num_runs': 2, 'random_seed': 42}
        simulator = Simulator(config)
        model = DummyModel(noise_scale=0.1, seed=42)
        
        data = pd.DataFrame({
            'time_step': [1, 2, 3],
            'entity_id': ['A', 'A', 'A'],
            'outcome': [0.8, 0.9, 0.85]
        })
        
        result = simulator.run(model, data)
        df = result.to_dataframe()
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 10  # 2 runs * 5 steps
        assert 'run_id' in df.columns
        assert 'time_step' in df.columns
        assert 'action' in df.columns
        assert 'outcome' in df.columns
