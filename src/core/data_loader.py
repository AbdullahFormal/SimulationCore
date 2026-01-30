"""
DataLoader: Load and validate historical CSV data.

This module handles data ingestion with strict schema validation and error reporting.
It ensures data quality by failing fast on schema mismatches or invalid data.
"""

import pandas as pd
import logging
from pathlib import Path
from typing import List, Optional

# Configure logger
logger = logging.getLogger(__name__)


class DataLoader:
    """
    Handles loading and validation of historical CSV data.
    
    This class enforces strict schema validation to ensure data quality.
    It will fail fast if the data doesn't match expected format or types.
    """
    
    # Expected schema definition
    REQUIRED_COLUMNS = ['time_step', 'entity_id', 'outcome']
    NUMERIC_COLUMNS = ['time_step', 'outcome']
    
    def __init__(self, expected_features: Optional[List[str]] = None):
        """
        Initialize the DataLoader.
        
        Args:
            expected_features: Optional list of feature column names to validate.
                             If None, will accept any additional columns beyond required ones.
        """
        self.expected_features = expected_features
        logger.info(f"DataLoader initialized with expected_features: {expected_features}")
    
    def load(self, path: str) -> pd.DataFrame:
        """
        Load CSV data with validation.
        
        This method loads a CSV file and performs strict schema validation:
        - Checks for required columns
        - Validates data types
        - Reports missing values
        - Ensures numeric columns are numeric
        
        Args:
            path: Path to the CSV file to load.
        
        Returns:
            Validated pandas DataFrame.
        
        Raises:
            FileNotFoundError: If the CSV file doesn't exist.
            ValueError: If schema validation fails or data is malformed.
        """
        # Check file exists
        file_path = Path(path)
        if not file_path.exists():
            raise FileNotFoundError(f"Data file not found: {path}")
        
        logger.info(f"Loading data from: {path}")
        
        # Load CSV
        try:
            df = pd.read_csv(path)
            logger.info(f"Loaded {len(df)} rows and {len(df.columns)} columns")
        except Exception as e:
            raise ValueError(f"Failed to read CSV file: {e}")
        
        # Validate schema
        self._validate_schema(df)
        
        # Validate data types
        self._validate_types(df)
        
        # Report missing values
        self._report_missing_values(df)
        
        logger.info("Data validation successful")
        return df
    
    def _validate_schema(self, df: pd.DataFrame) -> None:
        """
        Validate that all required columns are present.
        
        Args:
            df: DataFrame to validate.
        
        Raises:
            ValueError: If required columns are missing.
        """
        missing_columns = set(self.REQUIRED_COLUMNS) - set(df.columns)
        if missing_columns:
            raise ValueError(
                f"Schema validation failed. Missing required columns: {missing_columns}"
            )
        
        logger.debug(f"Schema validation passed. Columns: {list(df.columns)}")
    
    def _validate_types(self, df: pd.DataFrame) -> None:
        """
        Validate that numeric columns contain numeric data.
        
        Args:
            df: DataFrame to validate.
        
        Raises:
            ValueError: If numeric columns contain non-numeric data.
        """
        for col in self.NUMERIC_COLUMNS:
            if col not in df.columns:
                continue
            
            if not pd.api.types.is_numeric_dtype(df[col]):
                # Try to convert
                try:
                    df[col] = pd.to_numeric(df[col])
                    logger.warning(f"Converted column '{col}' to numeric type")
                except ValueError:
                    raise ValueError(
                        f"Type validation failed. Column '{col}' must be numeric"
                    )
        
        logger.debug("Type validation passed")
    
    def _report_missing_values(self, df: pd.DataFrame) -> None:
        """
        Report missing values in the dataset.
        
        Args:
            df: DataFrame to check for missing values.
        """
        missing_counts = df.isnull().sum()
        if missing_counts.any():
            logger.warning("Missing values detected:")
            for col, count in missing_counts[missing_counts > 0].items():
                pct = (count / len(df)) * 100
                logger.warning(f"  {col}: {count} missing ({pct:.2f}%)")
        else:
            logger.debug("No missing values detected")
