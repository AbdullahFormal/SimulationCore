"""
Integration tests for full simulation pipeline.

Tests end-to-end workflow from data loading to output generation.
"""

import pytest
import pandas as pd
import json
import sys
from pathlib import Path

from src.core.data_loader import DataLoader
from src.core.simulator import Simulator
from src.core.metrics import MetricsEngine
from src.utils.output import OutputWriter
from src.models.dummy import DummyModel


class TestIntegration:
    """Integration tests for full pipeline."""
    
    def test_full_pipeline(self, tmp_path):
        """Test complete simulation pipeline from data to output."""
        
        # 1. Create test data
        csv_data = """time_step,entity_id,feature_1,feature_2,outcome
1,A,0.5,1.2,0.8
2,A,0.6,1.3,0.9
3,A,0.7,1.1,0.85
1,B,0.3,0.9,0.6
2,B,0.35,1.0,0.65
"""
        data_file = tmp_path / "test_data.csv"
        data_file.write_text(csv_data)
        
        # 2. Load data
        loader = DataLoader()
        data = loader.load(str(data_file))
        assert len(data) == 5
        
        # 3. Initialize model
        model = DummyModel(noise_scale=0.1, seed=42)
        
        # 4. Run simulation
        config = {
            'num_steps': 5,
            'num_runs': 10,
            'random_seed': 42
        }
        simulator = Simulator(config)
        result = simulator.run(model, data)
        
        assert len(result.transitions) == 50  # 10 runs * 5 steps
        
        # 5. Compute metrics
        metrics_engine = MetricsEngine(aggregate_metrics=['mean', 'std', 'percentiles'])
        metrics = metrics_engine.compute(result)
        
        assert 'outcome_mean' in metrics
        assert 'outcome_std' in metrics
        assert 'outcome_percentiles' in metrics
        
        # 6. Write outputs
        output_writer = OutputWriter(output_dir=str(tmp_path / "outputs"))
        
        results_path = tmp_path / "outputs" / "results.csv"
        metrics_path = tmp_path / "outputs" / "metrics.json"
        
        output_writer.write_results(result, str(results_path))
        output_writer.write_metrics(metrics, str(metrics_path))
        
        # Verify files exist
        assert results_path.exists()
        assert metrics_path.exists()
        
        # Verify results CSV
        results_df = pd.read_csv(results_path)
        assert len(results_df) == 50
        assert 'run_id' in results_df.columns
        assert 'outcome' in results_df.columns
        
        # Verify metrics JSON
        with open(metrics_path, 'r') as f:
            metrics_data = json.load(f)
        
        assert 'metrics' in metrics_data
        assert 'generated_at' in metrics_data
    
    def test_reproducibility_full_pipeline(self, tmp_path):
        """Test that full pipeline is reproducible with same seed."""
        
        # Create test data
        csv_data = """time_step,entity_id,outcome
1,A,0.8
2,A,0.9
3,A,0.85
"""
        data_file = tmp_path / "test_data.csv"
        data_file.write_text(csv_data)
        
        # Configuration
        config = {
            'num_steps': 10,
            'num_runs': 20,
            'random_seed': 42
        }
        
        # Run pipeline twice
        results = []
        for i in range(2):
            loader = DataLoader()
            data = loader.load(str(data_file))
            
            model = DummyModel(noise_scale=0.1, seed=42)
            simulator = Simulator(config)
            result = simulator.run(model, data)
            
            metrics_engine = MetricsEngine()
            metrics = metrics_engine.compute(result)
            
            results.append(metrics)
        
        # Compare results
        assert results[0]['outcome_mean'] == results[1]['outcome_mean']
        assert results[0]['outcome_std'] == results[1]['outcome_std']
    
    def test_multi_run_variance(self, tmp_path):
        """Test that multi-run simulation captures variance."""
        
        csv_data = """time_step,entity_id,outcome
1,A,0.8
2,A,0.9
"""
        data_file = tmp_path / "test_data.csv"
        data_file.write_text(csv_data)
        
        loader = DataLoader()
        data = loader.load(str(data_file))
        
        # Run with multiple runs
        config = {
            'num_steps': 5,
            'num_runs': 100,  # Many runs to capture variance
            'random_seed': 42
        }
        
        model = DummyModel(noise_scale=0.5, seed=42)  # Larger noise
        simulator = Simulator(config)
        result = simulator.run(model, data)
        
        df = result.to_dataframe()
        
        # Check that there is variance across runs
        variance = df.groupby('time_step')['outcome'].std().mean()
        assert variance > 0.01  # Should have non-trivial variance
