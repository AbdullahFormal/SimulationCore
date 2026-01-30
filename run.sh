#!/bin/bash
# Quick-start script for simulation engine
# This script creates a virtual environment, installs dependencies, and runs the simulation

set -e  # Exit on error

echo "==================================="
echo "Simulation Engine - Quick Start"
echo "==================================="
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "✗ Python not found. Please install Python 3.7+"
    exit 1
fi

# Use python3 if available, otherwise python
PYTHON_CMD="python3"
if ! command -v python3 &> /dev/null; then
    PYTHON_CMD="python"
fi

PYTHON_VERSION=$($PYTHON_CMD --version 2>&1)
echo "✓ Python found: $PYTHON_VERSION"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    $PYTHON_CMD -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"

# Upgrade pip
echo ""
echo "Upgrading pip..."
python -m pip install --upgrade pip -q
echo "✓ pip upgraded"

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt -q
echo "✓ Dependencies installed"

# Run simulation
echo ""
echo "==================================="
echo "Running simulation..."
echo "==================================="
echo ""

python -m src.main --config configs/sim_config.yaml --data data/historical.csv

echo ""
echo "==================================="
echo "Simulation complete!"
echo "==================================="
echo ""
echo "Results saved to:"
echo "  - outputs/simulation_results.csv"
echo "  - outputs/summary_metrics.json"
echo ""
echo "To deactivate the virtual environment, run: deactivate"
