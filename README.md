# Modular Stochastic Simulation Engine

> **A generic, extensible simulation engine for modeling stochastic systems over time with pluggable ML models.**

This is infrastructure for testing ML decisions before deployment, running stress scenarios, and comparing models under controlled assumptions.

---

## 📚 Documentation Guide

**Choose your path:**
- 👔 **Business/Non-Technical**: Read the [Overview for Decision Makers](OVERVIEW.md) - Plain English explanation
- 🤝 **Client/Executive Summary**: See the [Client Summary](CLIENT_SUMMARY.md) - Professional case for adoption
- 👨‍💻 **Technical Implementation**: You're in the right place - Continue below for full technical docs
- 🗺️ **Future Features**: Check the [Development Roadmap](ROADMAP.md)

---

## Problem Statement

Most ML systems fail in production because **there is no simulation layer** to test decisions, stress scenarios, or compare models under controlled conditions.

This engine solves:
- **"How will this system behave before deployment?"** → Run simulations with baseline and ML models
- **"What happens if inputs change?"** → Scenario analysis with configurable parameters
- **"Is my ML model actually better than a baseline?"** → Direct comparison with transparent metrics

This is **infrastructure**, not prediction. It prioritizes **reproducibility**, **extensibility**, and **baseline comparisons**.

---

## System Architecture

```
┌─────────────────┐
│  Configuration  │ (YAML)
│  Historical Data│ (CSV)
└────────┬────────┘
         │
         v
    ┌────────────┐
    │ DataLoader │  ← Strict schema validation
    └─────┬──────┘
          │
          v
    ┌────────────┐
    │ Simulator  │  ← Multi-run state transitions
    └─────┬──────┘
          │
          v
    ┌────────────┐
    │   Model    │  ← Dummy or ML (pluggable)
    └─────┬──────┘
          │
          v
    ┌────────────┐
    │  Metrics   │  ← Aggregate statistics
    └─────┬──────┘
          │
          v
    ┌────────────┐
    │   Output   │  ← CSV + JSON results
    └────────────┘
```

**Core Principle**: No circular dependencies. Linear flow from data to outputs.

---

## Quick Start

### Option 1: Automated Setup (Recommended)

**Windows:**
```powershell
# One-time setup (creates venv, installs dependencies, runs tests)
.\setup.ps1

# Then run simulations anytime with:
.\run.ps1
```

**Unix/Mac:**
```bash
# Make scripts executable
chmod +x setup.sh run.sh

# One-time setup (creates venv, installs dependencies, runs tests)
./setup.sh

# Then run simulations anytime with:
./run.sh
```

### Option 2: Manual Setup

#### Step 1: Create Virtual Environment

**Windows:**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

**Unix/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

> **Note**: On Windows, if you get an execution policy error, run:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

#### Step 2: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### Step 3: Run Simulation

```bash
python -m src.main --config configs/sim_config.yaml --data data/historical.csv
```

#### Step 4: Deactivate Virtual Environment (when done)

```bash
deactivate
```

### 3. View Results

```bash
# View summary metrics
cat outputs/summary_metrics.json

# Or open in your preferred JSON viewer
```

---

## Configuration

Edit `configs/sim_config.yaml`:

```yaml
simulation:
  num_steps: 100        # Time steps per run
  num_runs: 500         # Number of simulation runs
  random_seed: 42       # For reproducibility

model:
  type: dummy           # Options: dummy | ml
  parameters:
    noise_scale: 0.1    # Model-specific parameters

metrics:
  aggregate:
    - mean
    - std
    - percentiles

output:
  results_path: outputs/simulation_results.csv
  metrics_path: outputs/summary_metrics.json
```

---

## Adding a New Model

All models must inherit from `BaseModel` and implement the `predict()` method.

### Step 1: Create Model File

Create `src/models/your_model.py`:

```python
from src.models.base import BaseModel
from typing import Dict, Any

class YourModel(BaseModel):
    def __init__(self, **parameters):
        """Initialize your model with parameters."""
        self.param = parameters.get('param', default_value)
    
    def predict(self, state: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate prediction given state and context.
        
        Args:
            state: Current system state (e.g., {'value': 0.5, 'entity_id': 'A'})
            context: Additional context (e.g., {'time_step': 1, 'features': {...}})
        
        Returns:
            Dictionary with 'action' and 'outcome' keys
        """
        # Your prediction logic here
        action = ...  # Your decision/action
        outcome = ...  # Predicted outcome
        
        return {'action': action, 'outcome': outcome}
```

### Step 2: Register in Main

Edit `src/main.py`, add to `initialize_model()`:

```python
elif model_type == 'your_model':
    from models.your_model import YourModel
    model = YourModel(**model_params)
```

### Step 3: Configure

Update `configs/sim_config.yaml`:

```yaml
model:
  type: your_model
  parameters:
    param: value
```

### Example: Using a Pre-Trained ML Model

For PyTorch models, use `MLHookModel`:

1. Train and save your model:
```python
torch.save(model.state_dict(), 'models/trained_model.pt')
```

2. Configure:
```yaml
model:
  type: ml
  parameters:
    model_path: models/trained_model.pt
    framework: pytorch
```

3. **Customize preprocessing** in `src/models/ml_hook.py`:
   - Edit `_preprocess_input()` to match your model's input format
   - Edit `_postprocess_output()` to extract action/outcome

---

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_simulator.py -v

# Run integration tests only
pytest tests/test_integration.py -v
```

**Reproducibility Test:**
```bash
# This verifies deterministic behavior
pytest tests/test_integration.py::TestIntegration::test_reproducibility_full_pipeline -v
```

---

## Data Format

Historical data must be CSV with required columns:

```csv
time_step,entity_id,feature_1,feature_2,...,outcome
1,A,0.5,1.2,0.8
2,A,0.6,1.3,0.9
...
```

**Required Columns:**
- `time_step` (integer): Time index
- `entity_id` (string): Entity identifier
- `outcome` (numeric): Historical outcome

**Optional Columns:**
- `feature_*` (numeric): Any number of feature columns

**Validation:**
- Missing values are allowed but logged
- Type mismatches cause immediate failure
- Schema violations raise clear errors

---

## Outputs

### 1. Simulation Results (`outputs/simulation_results.csv`)

Raw transition data:

```csv
run_id,time_step,state_value,action,outcome,entity_id
1,1,0.8,0.05,0.85,A
1,2,0.85,-0.02,0.83,A
...
```

### 2. Summary Metrics (`outputs/summary_metrics.json`)

Aggregated statistics:

```json
{
  "generated_at": "2026-01-20T22:10:00",
  "metrics": {
    "num_runs": 500,
    "num_steps": 100,
    "outcome_mean": 0.847,
    "outcome_std": 0.123,
    "outcome_percentiles": {
      "p25": 0.754,
      "p50": 0.845,
      "p75": 0.938,
      "p95": 1.065
    },
    "final_outcome_mean": 0.862,
    "per_timestep": { ... }
  }
}
```

---

## Assumptions

1. **Stochastic Process**: System is inherently probabilistic
2. **Markov Property**: State transitions depend only on current state (not full history)
3. **Fixed Horizon**: Simulation runs for a predetermined number of steps
4. **Independent Runs**: Each simulation run is independent
5. **CSV Format**: All data must be in CSV format (no other formats supported)
6. **Numeric Outcomes**: Outcomes must be numeric for metric computation

---

## Limitations

### Explicit Non-Goals

This engine does **NOT**:
- ❌ Provide any UI or dashboards
- ❌ Include real-time processing capabilities
- ❌ Optimize for deep learning training (inference only)
- ❌ Handle domain-specific optimizations
- ❌ Support distributed computing

### Technical Constraints

- **Single-threaded**: No parallel processing (can be extended)
- **In-memory**: All data loaded into memory
- **Python-only**: No compiled extensions
- **Simple state**: State is a flat dictionary, not complex objects

---

## Project Structure

```
simulation-engine-core/
├── src/
│   ├── core/
│   │   ├── data_loader.py      # CSV loading with validation
│   │   ├── simulator.py         # Simulation engine
│   │   └── metrics.py           # Statistics computation
│   ├── models/
│   │   ├── base.py              # Abstract model interface
│   │   ├── dummy.py             # Baseline model
│   │   └── ml_hook.py           # ML model integration
│   ├── utils/
│   │   └── output.py            # File writing
│   └── main.py                  # Entry point
├── data/
│   └── historical.csv           # Sample data
├── configs/
│   └── sim_config.yaml          # Configuration
├── outputs/                     # Results directory
├── tests/                       # Test suite
│   ├── test_data_loader.py
│   ├── test_models.py
│   ├── test_simulator.py
│   └── test_integration.py
├── requirements.txt             # Dependencies
├── run.sh / run.ps1            # Quick-start scripts
└── README.md                    # This file
```

---

## What This Project Signals

Building this demonstrates you understand:

✅ **Simulation before ML** – Infrastructure for testing before deployment  
✅ **Baseline comparisons** – Respecting simple models as benchmarks  
✅ **Reproducibility** – Strict seed control and deterministic behavior  
✅ **Extensibility** – Clean interfaces for adding new models  
✅ **Testing discipline** – Comprehensive test coverage  

This aligns directly with quantitative analysis, sports analytics, and operations research roles that value **infrastructure over hype**.

---

## License

MIT License - See LICENSE file for details.

---

## Support

For issues or questions:
1. Check the test suite for usage examples
2. Review `src/main.py` for orchestration logic
3. Examine `configs/sim_config.yaml` for configuration options
