"""
OutputWriter: Write simulation results to disk.

This module handles writing simulation results and metrics to CSV and JSON
files with proper formatting and timestamping.
"""

import json
import pandas as pd
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any
from ..core.simulator import SimulationResult

# Configure logger
logger = logging.getLogger(__name__)


class OutputWriter:
    """
    Handles writing simulation outputs to disk.
    
    This class writes simulation results to CSV and summary metrics to JSON,
    organizing outputs with timestamps for traceability.
    """
    
    def __init__(self, output_dir: str = "outputs"):
        """
        Initialize the OutputWriter.
        
        Args:
            output_dir: Directory to write output files
        """
        self.output_dir = Path(output_dir)
        
        # Create output directory if it doesn't exist
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"OutputWriter initialized with output_dir: {self.output_dir}")
    
    def write_results(self, result: SimulationResult, path: str = None) -> str:
        """
        Write simulation results to CSV.
        
        Args:
            result: SimulationResult object containing transitions
            path: Optional custom path. If None, uses default naming.
        
        Returns:
            Path to the written file
        """
        if path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"simulation_results_{timestamp}.csv"
            path = self.output_dir / filename
        else:
            path = Path(path)
        
        # Ensure parent directory exists
        path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Writing simulation results to: {path}")
        
        # Convert to DataFrame
        df = result.to_dataframe()
        
        if df.empty:
            logger.warning("No results to write")
            # Create empty CSV with headers if possible
            # Write empty file to maintain consistent behavior
            df.to_csv(path, index=False)
            return str(path)
        
        # Write to CSV
        df.to_csv(path, index=False)
        
        logger.info(f"Wrote {len(df)} rows to {path}")
        return str(path)
    
    def write_metrics(self, metrics: Dict[str, Any], path: str = None) -> str:
        """
        Write summary metrics to JSON.
        
        Args:
            metrics: Dictionary of computed metrics
            path: Optional custom path. If None, uses default naming.
        
        Returns:
            Path to the written file
        """
        if path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"summary_metrics_{timestamp}.json"
            path = self.output_dir / filename
        else:
            path = Path(path)
        
        # Ensure parent directory exists
        path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Writing metrics to: {path}")
        
        # Add metadata
        output_data = {
            'generated_at': datetime.now().isoformat(),
            'metrics': metrics
        }
        
        # Write to JSON with pretty formatting
        with open(path, 'w') as f:
            json.dump(output_data, f, indent=2)
        
        logger.info(f"Wrote metrics to {path}")
        return str(path)
    
    def write_both(
        self, 
        result: SimulationResult, 
        metrics: Dict[str, Any],
        results_path: str = None,
        metrics_path: str = None
    ) -> Dict[str, str]:
        """
        Write both results and metrics.
        
        Args:
            result: SimulationResult object
            metrics: Computed metrics dictionary
            results_path: Optional custom path for results CSV
            metrics_path: Optional custom path for metrics JSON
        
        Returns:
            Dictionary with paths to both written files
        """
        logger.info("Writing both results and metrics...")
        
        results_file = self.write_results(result, results_path)
        metrics_file = self.write_metrics(metrics, metrics_path)
        
        paths = {
            'results': results_file,
            'metrics': metrics_file
        }
        
        logger.info(f"Output files written: {paths}")
        return paths
