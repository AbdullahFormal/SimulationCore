"""
MetricsEngine: Compute summary statistics from simulation results.

This module aggregates outcomes across simulation runs and computes
descriptive statistics for analysis and comparison.
"""

import numpy as np
import pandas as pd
import logging
from typing import Dict, Any, List
from .simulator import SimulationResult

# Configure logger
logger = logging.getLogger(__name__)


class MetricsEngine:
    """
    Computes summary metrics from simulation results.
    
    This class aggregates outcomes across runs and time steps,
    computing mean, standard deviation, percentiles, and other statistics.
    """
    
    def __init__(self, aggregate_metrics: List[str] = None):
        """
        Initialize the MetricsEngine.
        
        Args:
            aggregate_metrics: List of metrics to compute.
                             Options: 'mean', 'std', 'percentiles'
                             If None, computes all available metrics.
        """
        if aggregate_metrics is None:
            aggregate_metrics = ['mean', 'std', 'percentiles']
        
        self.aggregate_metrics = aggregate_metrics
        logger.info(f"MetricsEngine initialized with metrics: {aggregate_metrics}")
    
    def compute(self, result: SimulationResult) -> Dict[str, Any]:
        """
        Compute summary metrics from simulation results.
        
        Args:
            result: SimulationResult object containing all transitions
        
        Returns:
            Dictionary with computed metrics
        """
        logger.info("Computing summary metrics...")
        
        # Convert to DataFrame for easier analysis
        df = result.to_dataframe()
        
        if df.empty:
            logger.warning("No data to compute metrics")
            return {}
        
        metrics = {
            'num_runs': result.num_runs,
            'num_steps': result.num_steps,
            'total_transitions': len(df),
            'config': result.config
        }
        
        # Compute outcome statistics
        outcomes = df['outcome'].values
        
        if 'mean' in self.aggregate_metrics:
            metrics['outcome_mean'] = float(np.mean(outcomes))
            logger.debug(f"Mean outcome: {metrics['outcome_mean']:.4f}")
        
        if 'std' in self.aggregate_metrics:
            metrics['outcome_std'] = float(np.std(outcomes))
            logger.debug(f"Std outcome: {metrics['outcome_std']:.4f}")
        
        if 'percentiles' in self.aggregate_metrics:
            percentiles = [25, 50, 75, 95]
            metrics['outcome_percentiles'] = {
                f'p{p}': float(np.percentile(outcomes, p))
                for p in percentiles
            }
            logger.debug(f"Percentiles: {metrics['outcome_percentiles']}")
        
        # Compute action statistics
        actions = df['action'].values
        metrics['action_mean'] = float(np.mean(actions))
        metrics['action_std'] = float(np.std(actions))
        
        # Per-timestep statistics (optional, useful for time-series analysis)
        timestep_stats = df.groupby('time_step')['outcome'].agg(['mean', 'std']).reset_index()
        metrics['per_timestep'] = {
            'time_steps': timestep_stats['time_step'].tolist(),
            'means': timestep_stats['mean'].tolist(),
            'stds': timestep_stats['std'].tolist()
        }
        
        # Per-run statistics
        run_final_outcomes = df.groupby('run_id')['outcome'].last()
        metrics['final_outcome_mean'] = float(run_final_outcomes.mean())
        metrics['final_outcome_std'] = float(run_final_outcomes.std())
        
        logger.info("Metrics computation completed")
        return metrics
    
    def compare(self, results: List[SimulationResult], labels: List[str] = None) -> Dict[str, Any]:
        """
        Compare multiple simulation results.
        
        Args:
            results: List of SimulationResult objects to compare
            labels: Optional labels for each result (e.g., 'baseline', 'ml_model')
        
        Returns:
            Dictionary with comparative metrics
        """
        if labels is None:
            labels = [f"model_{i}" for i in range(len(results))]
        
        logger.info(f"Comparing {len(results)} simulation results")
        
        comparison = {}
        
        for label, result in zip(labels, results):
            metrics = self.compute(result)
            comparison[label] = {
                'outcome_mean': metrics.get('outcome_mean'),
                'outcome_std': metrics.get('outcome_std'),
                'final_outcome_mean': metrics.get('final_outcome_mean'),
                'final_outcome_std': metrics.get('final_outcome_std')
            }
        
        # Compute differences if comparing two models
        if len(results) == 2:
            label1, label2 = labels[0], labels[1]
            comparison['difference'] = {
                'outcome_mean_diff': comparison[label2]['outcome_mean'] - comparison[label1]['outcome_mean'],
                'improvement_pct': (
                    (comparison[label2]['outcome_mean'] - comparison[label1]['outcome_mean']) 
                    / comparison[label1]['outcome_mean'] * 100
                    if comparison[label1]['outcome_mean'] != 0 else 0
                )
            }
        
        logger.info("Comparison completed")
        return comparison
