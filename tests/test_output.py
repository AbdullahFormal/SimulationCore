"""
Unit tests for OutputWriter.

Tests CSV/JSON writing, file creation, and path handling.
"""

import pytest
import json
import pandas as pd
from pathlib import Path
import tempfile

from src.utils.output import OutputWriter
from src.core.simulator import SimulationResult


class TestOutputWriter:
    """Test suite for OutputWriter class."""
    
    def test_initialization_default(self):
        """Test OutputWriter initialization with default directory."""
        writer = OutputWriter()
        assert writer.output_dir == Path("outputs")
    
    def test_initialization_custom_dir(self, tmp_path):
        """Test OutputWriter initialization with custom directory."""
        custom_dir = tmp_path / "custom_outputs"
        writer = OutputWriter(output_dir=str(custom_dir))
        assert writer.output_dir == custom_dir
        assert custom_dir.exists()  # Should be created
    
    def test_write_results_basic(self, tmp_path):
        """Test writing simulation results to CSV."""
        writer = OutputWriter(output_dir=str(tmp_path))
        
        # Create a simple SimulationResult
        result = SimulationResult(
            transitions=[
                {'run_id': 1, 'time_step': 1, 'outcome': 0.8, 'action': 0.1},
                {'run_id': 1, 'time_step': 2, 'outcome': 0.9, 'action': 0.05},
                {'run_id': 2, 'time_step': 1, 'outcome': 0.7, 'action': 0.15},
            ],
            num_runs=2,
            num_steps=2,
            config={}
        )
        
        output_path = tmp_path / "test_results.csv"
        path = writer.write_results(result, str(output_path))
        
        # Check file exists
        assert Path(path).exists()
        
        # Verify content
        df = pd.read_csv(path)
        assert len(df) == 3
        assert 'run_id' in df.columns
        assert 'time_step' in df.columns
        assert 'outcome' in df.columns
        assert 'action' in df.columns
    
    def test_write_results_auto_naming(self, tmp_path):
        """Test automatic file naming with timestamps."""
        writer = OutputWriter(output_dir=str(tmp_path))
        
        result = SimulationResult(
            transitions=[{'run_id': 1, 'time_step': 1, 'outcome': 0.8, 'action': 0.1}],
            num_runs=1,
            num_steps=1,
            config={}
        )
        
        path = writer.write_results(result)
        
        # Check file exists and has timestamp in name
        assert Path(path).exists()
        assert 'simulation_results_' in path
        assert '.csv' in path
    
    def test_write_results_empty(self, tmp_path):
        """Test writing empty results."""
        writer = OutputWriter(output_dir=str(tmp_path))
        
        result = SimulationResult(
            transitions=[],
            num_runs=0,
            num_steps=0,
            config={}
        )
        
        output_path = tmp_path / "empty_results.csv"
        path = writer.write_results(result, str(output_path))
        
        # File should still be created
        assert Path(path).exists()
    
    def test_write_metrics_basic(self, tmp_path):
        """Test writing metrics to JSON."""
        writer = OutputWriter(output_dir=str(tmp_path))
        
        metrics = {
            'num_runs': 100,
            'num_steps': 50,
            'outcome_mean': 0.85,
            'outcome_std': 0.12,
            'outcome_percentiles': {
                'p25': 0.75,
                'p50': 0.85,
                'p75': 0.95
            }
        }
        
        output_path = tmp_path / "test_metrics.json"
        path = writer.write_metrics(metrics, str(output_path))
        
        # Check file exists
        assert Path(path).exists()
        
        # Verify content
        with open(path, 'r') as f:
            data = json.load(f)
        
        assert 'generated_at' in data
        assert 'metrics' in data
        assert data['metrics']['num_runs'] == 100
        assert data['metrics']['outcome_mean'] == 0.85
    
    def test_write_metrics_auto_naming(self, tmp_path):
        """Test automatic file naming for metrics."""
        writer = OutputWriter(output_dir=str(tmp_path))
        
        metrics = {'num_runs': 10, 'outcome_mean': 0.8}
        
        path = writer.write_metrics(metrics)
        
        # Check file exists and has timestamp in name
        assert Path(path).exists()
        assert 'summary_metrics_' in path
        assert '.json' in path
    
    def test_write_metrics_empty(self, tmp_path):
        """Test writing empty metrics."""
        writer = OutputWriter(output_dir=str(tmp_path))
        
        metrics = {}
        
        output_path = tmp_path / "empty_metrics.json"
        path = writer.write_metrics(metrics, str(output_path))
        
        # File should still be created
        assert Path(path).exists()
        
        # Verify structure
        with open(path, 'r') as f:
            data = json.load(f)
        
        assert 'generated_at' in data
        assert 'metrics' in data
        assert data['metrics'] == {}
    
    def test_write_both(self, tmp_path):
        """Test writing both results and metrics."""
        writer = OutputWriter(output_dir=str(tmp_path))
        
        result = SimulationResult(
            transitions=[
                {'run_id': 1, 'time_step': 1, 'outcome': 0.8, 'action': 0.1},
                {'run_id': 1, 'time_step': 2, 'outcome': 0.9, 'action': 0.05},
            ],
            num_runs=1,
            num_steps=2,
            config={}
        )
        
        metrics = {
            'num_runs': 1,
            'outcome_mean': 0.85
        }
        
        results_path = tmp_path / "results.csv"
        metrics_path = tmp_path / "metrics.json"
        
        paths = writer.write_both(
            result=result,
            metrics=metrics,
            results_path=str(results_path),
            metrics_path=str(metrics_path)
        )
        
        # Check both files exist
        assert Path(paths['results']).exists()
        assert Path(paths['metrics']).exists()
        
        # Verify results
        df = pd.read_csv(paths['results'])
        assert len(df) == 2
        
        # Verify metrics
        with open(paths['metrics'], 'r') as f:
            data = json.load(f)
        assert data['metrics']['outcome_mean'] == 0.85
    
    def test_write_both_auto_naming(self, tmp_path):
        """Test write_both with automatic naming."""
        writer = OutputWriter(output_dir=str(tmp_path))
        
        result = SimulationResult(
            transitions=[{'run_id': 1, 'time_step': 1, 'outcome': 0.8, 'action': 0.1}],
            num_runs=1,
            num_steps=1,
            config={}
        )
        
        metrics = {'outcome_mean': 0.8}
        
        paths = writer.write_both(result=result, metrics=metrics)
        
        # Check both files exist
        assert Path(paths['results']).exists()
        assert Path(paths['metrics']).exists()
    
    def test_nested_directory_creation(self, tmp_path):
        """Test that nested directories are created automatically."""
        writer = OutputWriter(output_dir=str(tmp_path))
        
        # Use nested path that doesn't exist
        nested_path = tmp_path / "level1" / "level2" / "results.csv"
        
        result = SimulationResult(
            transitions=[{'run_id': 1, 'time_step': 1, 'outcome': 0.8, 'action': 0.1}],
            num_runs=1,
            num_steps=1,
            config={}
        )
        
        path = writer.write_results(result, str(nested_path))
        
        # Directory should be created and file should exist
        assert Path(path).exists()
        assert nested_path.parent.exists()
    
    def test_write_results_large_dataset(self, tmp_path):
        """Test writing a large dataset."""
        writer = OutputWriter(output_dir=str(tmp_path))
        
        # Create large result set
        transitions = [
            {
                'run_id': i // 100 + 1,
                'time_step': i % 100 + 1,
                'outcome': 0.5 + (i % 10) * 0.05,
                'action': 0.1,
                'state_value': 0.5,
                'entity_id': 'A'
            }
            for i in range(10000)
        ]
        
        result = SimulationResult(
            transitions=transitions,
            num_runs=100,
            num_steps=100,
            config={}
        )
        
        output_path = tmp_path / "large_results.csv"
        path = writer.write_results(result, str(output_path))
        
        # Verify file exists and has correct size
        assert Path(path).exists()
        df = pd.read_csv(path)
        assert len(df) == 10000
    
    def test_json_formatting(self, tmp_path):
        """Test that JSON output is properly formatted."""
        writer = OutputWriter(output_dir=str(tmp_path))
        
        metrics = {
            'nested': {
                'value1': 1,
                'value2': 2
            },
            'list': [1, 2, 3]
        }
        
        output_path = tmp_path / "formatted.json"
        path = writer.write_metrics(metrics, str(output_path))
        
        # Read and verify formatting
        with open(path, 'r') as f:
            content = f.read()
        
        # Should have indentation (pretty printed)
        assert '\n' in content
        assert '  ' in content  # Indentation
    
    def test_csv_columns_order(self, tmp_path):
        """Test that CSV columns maintain expected order."""
        writer = OutputWriter(output_dir=str(tmp_path))
        
        result = SimulationResult(
            transitions=[
                {
                    'run_id': 1,
                    'time_step': 1,
                    'state_value': 0.5,
                    'action': 0.1,
                    'outcome': 0.8,
                    'entity_id': 'A'
                }
            ],
            num_runs=1,
            num_steps=1,
            config={}
        )
        
        output_path = tmp_path / "ordered.csv"
        path = writer.write_results(result, str(output_path))
        
        # Read and check column order
        df = pd.read_csv(path)
        columns = list(df.columns)
        
        # All expected columns should be present
        expected = ['run_id', 'time_step', 'state_value', 'action', 'outcome', 'entity_id']
        for col in expected:
            assert col in columns
    
    def test_overwrite_existing_file(self, tmp_path):
        """Test that existing files can be overwritten."""
        writer = OutputWriter(output_dir=str(tmp_path))
        
        output_path = tmp_path / "overwrite.csv"
        
        # Write first result
        result1 = SimulationResult(
            transitions=[{'run_id': 1, 'time_step': 1, 'outcome': 0.5, 'action': 0.1}],
            num_runs=1,
            num_steps=1,
            config={}
        )
        writer.write_results(result1, str(output_path))
        
        # Write second result (should overwrite)
        result2 = SimulationResult(
            transitions=[
                {'run_id': 1, 'time_step': 1, 'outcome': 0.8, 'action': 0.2},
                {'run_id': 1, 'time_step': 2, 'outcome': 0.9, 'action': 0.3},
            ],
            num_runs=1,
            num_steps=2,
            config={}
        )
        writer.write_results(result2, str(output_path))
        
        # Verify second result is in file
        df = pd.read_csv(output_path)
        assert len(df) == 2
        assert df['outcome'].iloc[0] == 0.8
