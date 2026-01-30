"""
Configuration Validator: Validate simulation configuration files.

This module provides comprehensive validation for YAML configuration files,
ensuring all required fields are present, values are within valid ranges,
and model-specific parameters are correct.
"""

import logging
from pathlib import Path
from typing import Dict, Any, List, Tuple, Union

# Configure logger
logger = logging.getLogger(__name__)


class ConfigValidationError(Exception):
    """Custom exception for configuration validation errors."""
    pass


class ConfigValidator:
    """
    Validates simulation configuration with comprehensive checks.
    
    This class performs schema validation, type checking, range validation,
    and model-specific parameter validation to ensure configurations are
    correct before simulation starts.
    """
    
    # Required top-level sections
    REQUIRED_SECTIONS = ['simulation', 'model', 'output']
    
    # Required fields per section
    REQUIRED_FIELDS = {
        'simulation': ['num_steps', 'num_runs', 'random_seed'],
        'model': ['type'],
        'output': ['results_path', 'metrics_path']
    }
    
    # Valid model types
    VALID_MODEL_TYPES = ['dummy', 'ml']
    
    # Valid aggregate metrics
    VALID_METRICS = ['mean', 'std', 'percentiles', 'min', 'max', 'median']
    
    def __init__(self):
        """Initialize the ConfigValidator."""
        self.errors: List[str] = []
        self.warnings: List[str] = []
        logger.info("ConfigValidator initialized")
    
    def validate(self, config: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
        """
        Validate a configuration dictionary.
        
        Args:
            config: Configuration dictionary to validate
        
        Returns:
            Tuple of (is_valid, errors, warnings)
            - is_valid: True if config is valid, False otherwise
            - errors: List of error messages (critical issues)
            - warnings: List of warning messages (non-critical issues)
        """
        logger.info("Starting configuration validation")
        self.errors = []
        self.warnings = []
        
        # 1. Validate required sections
        self._validate_sections(config)
        
        # 2. Validate simulation section
        if 'simulation' in config:
            self._validate_simulation(config['simulation'])
        
        # 3. Validate model section
        if 'model' in config:
            self._validate_model(config['model'])
        
        # 4. Validate metrics section (optional)
        if 'metrics' in config:
            self._validate_metrics(config['metrics'])
        
        # 5. Validate output section
        if 'output' in config:
            self._validate_output(config['output'])
        
        # Determine if valid
        is_valid = len(self.errors) == 0
        
        if is_valid:
            logger.info("Configuration validation passed")
        else:
            logger.error(f"Configuration validation failed with {len(self.errors)} errors")
        
        if self.warnings:
            logger.warning(f"Configuration has {len(self.warnings)} warnings")
        
        return is_valid, self.errors, self.warnings
    
    def validate_and_raise(self, config: Dict[str, Any]) -> None:
        """
        Validate configuration and raise exception if invalid.
        
        Args:
            config: Configuration dictionary to validate
        
        Raises:
            ConfigValidationError: If configuration is invalid
        """
        is_valid, errors, warnings = self.validate(config)
        
        if not is_valid:
            error_msg = "Configuration validation failed:\n"
            error_msg += "\n".join(f"  - {err}" for err in errors)
            raise ConfigValidationError(error_msg)
        
        # Log warnings even if valid
        for warning in warnings:
            logger.warning(warning)
    
    def _validate_sections(self, config: Dict[str, Any]) -> None:
        """Validate that all required top-level sections are present."""
        for section in self.REQUIRED_SECTIONS:
            if section not in config:
                self.errors.append(f"Missing required section: '{section}'")
            elif not isinstance(config[section], dict):
                self.errors.append(
                    f"Section '{section}' must be a dictionary, got {type(config[section]).__name__}"
                )
    
    def _validate_simulation(self, sim_config: Dict[str, Any]) -> None:
        """Validate the simulation section."""
        # Check required fields
        for field in self.REQUIRED_FIELDS['simulation']:
            if field not in sim_config:
                self.errors.append(f"Missing required field: simulation.{field}")
        
        # Validate num_steps
        if 'num_steps' in sim_config:
            num_steps = sim_config['num_steps']
            if not isinstance(num_steps, int):
                self.errors.append(
                    f"simulation.num_steps must be an integer, got {type(num_steps).__name__}"
                )
            elif num_steps <= 0:
                self.errors.append(
                    f"simulation.num_steps must be positive, got {num_steps}"
                )
            elif num_steps > 100000:
                self.warnings.append(
                    f"simulation.num_steps is very large ({num_steps}). "
                    "This may cause performance issues."
                )
        
        # Validate num_runs
        if 'num_runs' in sim_config:
            num_runs = sim_config['num_runs']
            if not isinstance(num_runs, int):
                self.errors.append(
                    f"simulation.num_runs must be an integer, got {type(num_runs).__name__}"
                )
            elif num_runs <= 0:
                self.errors.append(
                    f"simulation.num_runs must be positive, got {num_runs}"
                )
            elif num_runs > 10000:
                self.warnings.append(
                    f"simulation.num_runs is very large ({num_runs}). "
                    "This may cause performance issues."
                )
        
        # Validate random_seed
        if 'random_seed' in sim_config:
            random_seed = sim_config['random_seed']
            if not isinstance(random_seed, int):
                self.errors.append(
                    f"simulation.random_seed must be an integer, got {type(random_seed).__name__}"
                )
    
    def _validate_model(self, model_config: Dict[str, Any]) -> None:
        """Validate the model section."""
        # Check model type
        if 'type' not in model_config:
            self.errors.append("Missing required field: model.type")
            return
        
        model_type = model_config['type']
        if not isinstance(model_type, str):
            self.errors.append(
                f"model.type must be a string, got {type(model_type).__name__}"
            )
            return
        
        if model_type not in self.VALID_MODEL_TYPES:
            self.errors.append(
                f"Invalid model.type: '{model_type}'. "
                f"Valid types: {', '.join(self.VALID_MODEL_TYPES)}"
            )
            return
        
        # Validate model-specific parameters
        if 'parameters' in model_config:
            params = model_config['parameters']
            if not isinstance(params, dict):
                self.errors.append(
                    f"model.parameters must be a dictionary, got {type(params).__name__}"
                )
            else:
                self._validate_model_parameters(model_type, params)
        else:
            self.warnings.append("model.parameters not specified. Using defaults.")
    
    def _validate_model_parameters(self, model_type: str, params: Dict[str, Any]) -> None:
        """Validate model-specific parameters."""
        if model_type == 'dummy':
            # Validate noise_scale for dummy model
            if 'noise_scale' in params:
                noise_scale: Any = params['noise_scale']
                if not isinstance(noise_scale, (int, float)):
                    self.errors.append(
                        f"model.parameters.noise_scale must be numeric, "
                        f"got {type(noise_scale).__name__}"
                    )
                elif float(noise_scale) < 0:
                    self.errors.append(
                        f"model.parameters.noise_scale must be non-negative, got {noise_scale}"
                    )
                elif float(noise_scale) > 10:
                    self.warnings.append(
                        f"model.parameters.noise_scale is very large ({noise_scale}). "
                        "This may produce unstable results."
                    )
        
        elif model_type == 'ml':
            # Validate ML model parameters
            if 'model_path' not in params:
                self.errors.append(
                    "model.parameters.model_path is required for ML models"
                )
            else:
                model_path = Path(str(params['model_path']))
                if not model_path.exists():
                    self.errors.append(
                        f"model.parameters.model_path does not exist: {params['model_path']}"
                    )
            
            # Validate framework if specified
            if 'framework' in params:
                framework: str = str(params['framework'])
                valid_frameworks: List[str] = ['pytorch', 'tensorflow']
                if framework not in valid_frameworks:
                    self.errors.append(
                        f"model.parameters.framework must be one of {valid_frameworks}, "
                        f"got '{framework}'"
                    )
    
    def _validate_metrics(self, metrics_config: Dict[str, Any]) -> None:
        """Validate the metrics section (optional)."""
        if 'aggregate' in metrics_config:
            aggregate: Any = metrics_config['aggregate']
            
            if not isinstance(aggregate, list):
                self.errors.append(
                    f"metrics.aggregate must be a list, got {type(aggregate).__name__}"
                )
                return
            
            # Validate each metric
            for metric in aggregate:
                if not isinstance(metric, str):
                    self.errors.append(
                        f"metrics.aggregate items must be strings, got {type(metric).__name__}"
                    )
                elif metric not in self.VALID_METRICS:
                    self.warnings.append(
                        f"Unknown metric: '{metric}'. "
                        f"Valid metrics: {', '.join(self.VALID_METRICS)}"
                    )
    
    def _validate_output(self, output_config: Dict[str, Any]) -> None:
        """Validate the output section."""
        # Check required fields
        for field in self.REQUIRED_FIELDS['output']:
            if field not in output_config:
                self.errors.append(f"Missing required field: output.{field}")
        
        # Validate paths
        for path_field in ['results_path', 'metrics_path']:
            if path_field in output_config:
                path_value = output_config[path_field]
                if not isinstance(path_value, str):
                    self.errors.append(
                        f"output.{path_field} must be a string, got {type(path_value).__name__}"
                    )
                else:
                    # Check if parent directory exists or can be created
                    path = Path(path_value)
                    parent_dir = path.parent
                    
                    # Warn if parent directory doesn't exist (will be created)
                    if not parent_dir.exists():
                        self.warnings.append(
                            f"output.{path_field} parent directory does not exist: {parent_dir}. "
                            "It will be created automatically."
                        )


def validate_config_file(config_path: str) -> Tuple[bool, List[str], List[str]]:
    """
    Load and validate a configuration file.
    
    Args:
        config_path: Path to YAML configuration file
    
    Returns:
        Tuple of (is_valid, errors, warnings)
    
    Raises:
        FileNotFoundError: If config file doesn't exist
        Exception: If config file cannot be parsed
    """
    import yaml
    
    config_file = Path(config_path)
    if not config_file.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    # Load config
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # Validate
    validator = ConfigValidator()
    return validator.validate(config)
