"""
Unit tests for ConfigValidator.

Tests configuration validation, error detection, and edge cases.
"""

import pytest
import tempfile
import yaml
from pathlib import Path

from src.utils.config_validator import (
    ConfigValidator, 
    ConfigValidationError, 
    validate_config_file
)


class TestConfigValidator:
    """Test suite for ConfigValidator class."""
    
    def test_valid_minimal_config(self):
        """Test validation of a minimal valid configuration."""
        config = {
            'simulation': {
                'num_steps': 100,
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'dummy'
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_valid_full_config(self):
        """Test validation of a complete configuration."""
        config = {
            'simulation': {
                'num_steps': 100,
                'num_runs': 500,
                'random_seed': 42
            },
            'model': {
                'type': 'dummy',
                'parameters': {
                    'noise_scale': 0.1
                }
            },
            'metrics': {
                'aggregate': ['mean', 'std', 'percentiles']
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_missing_required_section(self):
        """Test detection of missing required sections."""
        config = {
            'simulation': {
                'num_steps': 100,
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'dummy'
            }
            # Missing 'output' section
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is False
        assert any('output' in err.lower() for err in errors)
    
    def test_missing_required_field_simulation(self):
        """Test detection of missing required fields in simulation section."""
        config = {
            'simulation': {
                'num_steps': 100,
                # Missing num_runs and random_seed
            },
            'model': {
                'type': 'dummy'
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is False
        assert any('num_runs' in err for err in errors)
        assert any('random_seed' in err for err in errors)
    
    def test_invalid_num_steps_type(self):
        """Test detection of invalid num_steps type."""
        config = {
            'simulation': {
                'num_steps': "100",  # String instead of int
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'dummy'
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is False
        assert any('num_steps' in err and 'integer' in err.lower() for err in errors)
    
    def test_negative_num_steps(self):
        """Test detection of negative num_steps."""
        config = {
            'simulation': {
                'num_steps': -10,
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'dummy'
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is False
        assert any('positive' in err.lower() for err in errors)
    
    def test_zero_num_steps(self):
        """Test detection of zero num_steps."""
        config = {
            'simulation': {
                'num_steps': 0,
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'dummy'
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is False
        assert any('positive' in err.lower() for err in errors)
    
    def test_large_num_steps_warning(self):
        """Test warning for very large num_steps."""
        config = {
            'simulation': {
                'num_steps': 200000,  # Very large
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'dummy'
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is True  # Still valid, just warns
        assert len(warnings) > 0
        assert any('performance' in warn.lower() for warn in warnings)
    
    def test_invalid_model_type(self):
        """Test detection of invalid model type."""
        config = {
            'simulation': {
                'num_steps': 100,
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'invalid_model'
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is False
        assert any('invalid model.type' in err.lower() for err in errors)
    
    def test_missing_ml_model_path(self):
        """Test detection of missing model_path for ML models."""
        config = {
            'simulation': {
                'num_steps': 100,
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'ml',
                'parameters': {
                    'framework': 'pytorch'
                }
                # Missing model_path
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is False
        assert any('model_path' in err for err in errors)
    
    def test_nonexistent_ml_model_path(self):
        """Test detection of non-existent model file."""
        config = {
            'simulation': {
                'num_steps': 100,
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'ml',
                'parameters': {
                    'model_path': 'nonexistent_model.pt',
                    'framework': 'pytorch'
                }
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is False
        assert any('does not exist' in err for err in errors)
    
    def test_invalid_framework(self):
        """Test detection of invalid ML framework."""
        config = {
            'simulation': {
                'num_steps': 100,
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'ml',
                'parameters': {
                    'model_path': 'model.pt',  # Will fail on existence check anyway
                    'framework': 'invalid_framework'
                }
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is False
        assert any('framework' in err for err in errors)
    
    def test_negative_noise_scale(self):
        """Test detection of negative noise_scale."""
        config = {
            'simulation': {
                'num_steps': 100,
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'dummy',
                'parameters': {
                    'noise_scale': -0.5
                }
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is False
        assert any('noise_scale' in err and 'non-negative' in err for err in errors)
    
    def test_large_noise_scale_warning(self):
        """Test warning for very large noise_scale."""
        config = {
            'simulation': {
                'num_steps': 100,
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'dummy',
                'parameters': {
                    'noise_scale': 50.0
                }
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is True
        assert len(warnings) > 0
    
    def test_invalid_metrics(self):
        """Test validation of metrics section."""
        config = {
            'simulation': {
                'num_steps': 100,
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'dummy'
            },
            'metrics': {
                'aggregate': 'mean'  # Should be a list
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is False
        assert any('aggregate' in err and 'list' in err.lower() for err in errors)
    
    def test_validate_and_raise_valid(self):
        """Test validate_and_raise with valid config."""
        config = {
            'simulation': {
                'num_steps': 100,
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'dummy'
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        # Should not raise
        validator.validate_and_raise(config)
    
    def test_validate_and_raise_invalid(self):
        """Test validate_and_raise with invalid config."""
        config = {
            'simulation': {
                'num_steps': -10,  # Invalid
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'dummy'
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        with pytest.raises(ConfigValidationError):
            validator.validate_and_raise(config)
    
    def test_validate_config_file(self, tmp_path):
        """Test validation of a config file."""
        config = {
            'simulation': {
                'num_steps': 100,
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'dummy'
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        # Write config to file
        config_file = tmp_path / "test_config.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config, f)
        
        # Validate file
        is_valid, errors, warnings = validate_config_file(str(config_file))
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_config_file_missing(self):
        """Test error when config file doesn't exist."""
        with pytest.raises(FileNotFoundError):
            validate_config_file('nonexistent_config.yaml')
    
    def test_section_not_dict(self):
        """Test error when section is not a dictionary."""
        config = {
            'simulation': "not a dict",  # Should be dict
            'model': {
                'type': 'dummy'
            },
            'output': {
                'results_path': 'outputs/results.csv',
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is False
        assert any('dictionary' in err.lower() for err in errors)
    
    def test_missing_output_paths(self):
        """Test detection of missing output paths."""
        config = {
            'simulation': {
                'num_steps': 100,
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'dummy'
            },
            'output': {
                # Missing results_path and metrics_path
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is False
        assert any('results_path' in err for err in errors)
        assert any('metrics_path' in err for err in errors)
    
    def test_output_path_wrong_type(self):
        """Test detection of wrong type for output paths."""
        config = {
            'simulation': {
                'num_steps': 100,
                'num_runs': 10,
                'random_seed': 42
            },
            'model': {
                'type': 'dummy'
            },
            'output': {
                'results_path': 123,  # Should be string
                'metrics_path': 'outputs/metrics.json'
            }
        }
        
        validator = ConfigValidator()
        is_valid, errors, warnings = validator.validate(config)
        
        assert is_valid is False
        assert any('results_path' in err and 'string' in err.lower() for err in errors)
