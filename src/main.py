"""
Main entry point for the simulation engine.

This module orchestrates the entire simulation pipeline:
1. Load configuration
2. Load historical data
3. Initialize model (dummy or ML)
4. Run simulation
5. Compute metrics
6. Write outputs
"""

import argparse
import logging
import yaml
import sys
from pathlib import Path

from .core.data_loader import DataLoader
from .core.simulator import Simulator
from .core.metrics import MetricsEngine
from .utils.output import OutputWriter
from .utils.config_validator import ConfigValidator, ConfigValidationError
from .models.dummy import DummyModel
from .models.ml_hook import MLHookModel

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('simulation.log')
    ]
)
logger = logging.getLogger(__name__)


def load_config(config_path: str) -> dict:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to YAML config file
    
    Returns:
        Configuration dictionary
    """
    logger.info(f"Loading configuration from: {config_path}")
    
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    logger.info("Configuration loaded successfully")
    
    # Validate configuration
    logger.info("Validating configuration...")
    validator = ConfigValidator()
    try:
        validator.validate_and_raise(config)
        logger.info("Configuration validation passed")
    except ConfigValidationError as e:
        logger.error(f"Configuration validation failed: {e}")
        raise
    
    return config


def initialize_model(config: dict):
    """
    Initialize the appropriate model based on configuration.
    
    Args:
        config: Configuration dictionary
    
    Returns:
        Model instance implementing BaseModel interface
    """
    model_config = config.get('model', {})
    model_type = model_config.get('type', 'dummy')
    model_params = model_config.get('parameters', {})
    
    logger.info(f"Initializing model: {model_type}")
    
    if model_type == 'dummy':
        # Initialize DummyModel
        noise_scale = model_params.get('noise_scale', 0.1)
        seed = config.get('simulation', {}).get('random_seed', 42)
        model = DummyModel(noise_scale=noise_scale, seed=seed)
        
    elif model_type == 'ml':
        # Initialize MLHookModel
        model_path = model_params.get('model_path')
        if not model_path:
            raise ValueError(
                "ML model type specified but no model_path provided in config. "
                "Please add 'model_path' to model.parameters in config."
            )
        
        framework = model_params.get('framework', 'pytorch')
        model = MLHookModel(model_path=model_path, framework=framework)
        
    else:
        raise ValueError(
            f"Unknown model type: {model_type}. "
            f"Supported types: 'dummy', 'ml'"
        )
    
    logger.info(f"Model initialized: {model}")
    return model


def main(config_path: str, data_path: str):
    """
    Main execution function.
    
    Args:
        config_path: Path to configuration YAML
        data_path: Path to historical CSV data
    """
    logger.info("=" * 60)
    logger.info("SIMULATION ENGINE STARTING")
    logger.info("=" * 60)
    
    try:
        # 1. Load configuration
        config = load_config(config_path)
        
        # 2. Load data
        logger.info("Loading historical data...")
        data_loader = DataLoader()
        data = data_loader.load(data_path)
        logger.info(f"Loaded {len(data)} data points")
        
        # 3. Initialize model
        model = initialize_model(config)
        
        # 4. Initialize simulator
        sim_config = config.get('simulation', {})
        simulator = Simulator(sim_config)
        
        # 5. Run simulation
        logger.info("Starting simulation...")
        result = simulator.run(model, data)
        logger.info(f"Simulation completed: {result.num_runs} runs, {result.num_steps} steps each")
        
        # 6. Compute metrics
        logger.info("Computing metrics...")
        metrics_config = config.get('metrics', {})
        aggregate_metrics = metrics_config.get('aggregate', ['mean', 'std', 'percentiles'])
        metrics_engine = MetricsEngine(aggregate_metrics=aggregate_metrics)
        metrics = metrics_engine.compute(result)
        
        # 7. Write outputs
        logger.info("Writing outputs...")
        output_config = config.get('output', {})
        results_path = output_config.get('results_path', 'outputs/simulation_results.csv')
        metrics_path = output_config.get('metrics_path', 'outputs/summary_metrics.json')
        
        output_writer = OutputWriter()
        paths = output_writer.write_both(
            result=result,
            metrics=metrics,
            results_path=results_path,
            metrics_path=metrics_path
        )
        
        # 8. Summary
        logger.info("=" * 60)
        logger.info("SIMULATION COMPLETED SUCCESSFULLY")
        logger.info("=" * 60)
        logger.info(f"Results written to: {paths['results']}")
        logger.info(f"Metrics written to: {paths['metrics']}")
        logger.info(f"Total transitions: {len(result.transitions)}")
        logger.info(f"Mean outcome: {metrics.get('outcome_mean', 'N/A')}")
        logger.info(f"Std outcome: {metrics.get('outcome_std', 'N/A')}")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Simulation failed with error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Run stochastic simulation with configurable models'
    )
    parser.add_argument(
        '--config',
        type=str,
        default='configs/sim_config.yaml',
        help='Path to configuration YAML file'
    )
    parser.add_argument(
        '--data',
        type=str,
        default='data/historical.csv',
        help='Path to historical CSV data'
    )
    
    args = parser.parse_args()
    
    main(args.config, args.data)
