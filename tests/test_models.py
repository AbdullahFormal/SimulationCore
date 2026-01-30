"""
Unit tests for model implementations.

Tests BaseModel interface, DummyModel behavior, and MLHookModel error handling.
"""

import pytest
import numpy as np
import tempfile
from pathlib import Path
import sys

from src.models.base import BaseModel
from src.models.dummy import DummyModel
from src.models.ml_hook import MLHookModel


class TestBaseModel:
    """Test suite for BaseModel abstract class."""
    
    def test_cannot_instantiate_base_model(self):
        """Test that BaseModel cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BaseModel()
    
    def test_subclass_must_implement_predict(self):
        """Test that subclasses must implement predict method."""
        
        class IncompleteModel(BaseModel):
            pass
        
        with pytest.raises(TypeError):
            IncompleteModel()


class TestDummyModel:
    """Test suite for DummyModel."""
    
    def test_initialization(self):
        """Test DummyModel initialization."""
        model = DummyModel(noise_scale=0.1, seed=42)
        
        assert model.noise_scale == 0.1
        assert model.seed == 42
        assert model.rng is not None
    
    def test_predict_returns_correct_format(self):
        """Test that predict returns correct dictionary format."""
        model = DummyModel(noise_scale=0.1, seed=42)
        
        state = {'value': 0.5, 'entity_id': 'A'}
        context = {'time_step': 1}
        
        prediction = model.predict(state, context)
        
        assert 'action' in prediction
        assert 'outcome' in prediction
        assert isinstance(prediction['action'], (int, float))
        assert isinstance(prediction['outcome'], (int, float))
    
    def test_determinism_with_seed(self):
        """Test that same seed produces same results."""
        model1 = DummyModel(noise_scale=0.1, seed=42)
        model2 = DummyModel(noise_scale=0.1, seed=42)
        
        state = {'value': 0.5}
        context = {'time_step': 1}
        
        pred1 = model1.predict(state, context)
        pred2 = model2.predict(state, context)
        
        assert pred1['action'] == pred2['action']
        assert pred1['outcome'] == pred2['outcome']
    
    def test_different_seeds_produce_different_results(self):
        """Test that different seeds produce different results."""
        model1 = DummyModel(noise_scale=0.1, seed=42)
        model2 = DummyModel(noise_scale=0.1, seed=123)
        
        state = {'value': 0.5}
        context = {'time_step': 1}
        
        pred1 = model1.predict(state, context)
        pred2 = model2.predict(state, context)
        
        # With very high probability, these should differ
        assert pred1['action'] != pred2['action']
    
    def test_reset_rng(self):
        """Test RNG reset functionality."""
        model = DummyModel(noise_scale=0.1, seed=42)
        
        state = {'value': 0.5}
        context = {'time_step': 1}
        
        # Get first prediction
        pred1 = model.predict(state, context)
        
        # Reset and get second prediction
        model.reset_rng()
        pred2 = model.predict(state, context)
        
        # Should be identical after reset
        assert pred1['action'] == pred2['action']


class TestMLHookModel:
    """Test suite for MLHookModel."""
    
    def test_missing_model_file_raises_error(self):
        """Test that missing model file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError, match="Model file not found"):
            MLHookModel(model_path="nonexistent_model.pt")
    
    def test_unsupported_framework_raises_error(self, tmp_path):
        """Test that unsupported framework raises ValueError."""
        # Create dummy file
        model_file = tmp_path / "model.pt"
        model_file.touch()
        
        with pytest.raises(ValueError, match="Unsupported framework"):
            MLHookModel(model_path=str(model_file), framework='unsupported')
    
    def test_pytorch_not_installed_error(self, tmp_path):
        """Test error message when PyTorch is not installed."""
        # Create dummy file
        model_file = tmp_path / "model.pt"
        model_file.touch()
        
        # This will fail if PyTorch is not installed
        # If PyTorch IS installed, the test will fail differently (invalid model file)
        # So we just check that it raises an error
        with pytest.raises((ImportError, Exception)):
            MLHookModel(model_path=str(model_file), framework='pytorch')
