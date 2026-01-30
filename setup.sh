#!/bin/bash
# Setup script for Unix/Mac - Creates virtual environment and installs dependencies
# Run this once before using the simulation engine

set -e  # Exit on error

echo "==================================="
echo "Simulation Engine - Setup"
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

# Remove existing venv if requested
if [ -d "venv" ]; then
    read -p "Virtual environment already exists. Recreate? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Removing existing virtual environment..."
        rm -rf venv
    else
        echo "Keeping existing virtual environment"
        exit 0
    fi
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
$PYTHON_CMD -m venv venv
echo "✓ Virtual environment created"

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
pip install -r requirements.txt

echo "✓ Dependencies installed"

# Run tests to verify installation
echo ""
echo "Running tests to verify installation..."
pytest tests/ -v --tb=short

echo ""
echo "==================================="
echo "✓ Setup complete!"
echo "==================================="
echo ""
echo "You can now run the simulation using:"
echo "  ./run.sh"
echo ""
echo "Or activate the venv and run manually:"
echo "  source venv/bin/activate"
echo "  python -m src.main --config configs/sim_config.yaml --data data/historical.csv"
