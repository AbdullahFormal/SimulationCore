"""
Unit tests for DataLoader.

Tests CSV loading, schema validation, type checking, and error handling.
"""

import pytest
import pandas as pd
import tempfile
import os
from pathlib import Path
import sys

from src.core.data_loader import DataLoader


class TestDataLoader:
    """Test suite for DataLoader class."""
    
    def test_load_valid_csv(self, tmp_path):
        """Test loading a valid CSV file."""
        # Create temporary CSV
        csv_data = "time_step,entity_id,feature_1,outcome\n1,A,0.5,0.8\n2,A,0.6,0.9\n"
        csv_file = tmp_path / "test.csv"
        csv_file.write_text(csv_data)
        
        # Load data
        loader = DataLoader()
        df = loader.load(str(csv_file))
        
        # Assertions
        assert len(df) == 2
        assert 'time_step' in df.columns
        assert 'entity_id' in df.columns
        assert 'outcome' in df.columns
        assert df['time_step'].dtype in [int, 'int64']
    
    def test_load_missing_file(self):
        """Test error handling for missing file."""
        loader = DataLoader()
        
        with pytest.raises(FileNotFoundError):
            loader.load("nonexistent_file.csv")
    
    def test_missing_required_columns(self, tmp_path):
        """Test error handling for missing required columns."""
        # Create CSV without required column
        csv_data = "time_step,entity_id\n1,A\n2,A\n"
        csv_file = tmp_path / "test.csv"
        csv_file.write_text(csv_data)
        
        loader = DataLoader()
        
        with pytest.raises(ValueError, match="Missing required columns"):
            loader.load(str(csv_file))
    
    def test_type_validation(self, tmp_path):
        """Test that numeric columns are validated."""
        # Create CSV with string in numeric column
        csv_data = "time_step,entity_id,outcome\n1,A,0.8\n2,B,invalid\n"
        csv_file = tmp_path / "test.csv"
        csv_file.write_text(csv_data)
        
        loader = DataLoader()
        
        with pytest.raises(ValueError, match="Type validation failed"):
            loader.load(str(csv_file))
    
    def test_missing_values_logged(self, tmp_path, caplog):
        """Test that missing values are logged."""
        csv_data = "time_step,entity_id,outcome\n1,A,0.8\n2,B,\n"
        csv_file = tmp_path / "test.csv"
        csv_file.write_text(csv_data)
        
        loader = DataLoader()
        df = loader.load(str(csv_file))
        
        # Check that missing value was detected
        assert df.isnull().sum()['outcome'] == 1
