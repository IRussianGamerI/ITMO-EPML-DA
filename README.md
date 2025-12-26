# EPML_DA

[![Documentation](https://img.shields.io/badge/docs-MkDocs-blue)](https://irussiangameri.github.io/EPML_DA/)
[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Engineering Practices in Machine Learning and Data Analysis - ITMO AI Talent Hub

## Documentation

Full documentation is available at: **[https://irussiangameri.github.io/EPML_DA/](https://irussiangameri.github.io/EPML_DA/)**

### Local Documentation

```bash
# Install documentation dependencies
uv sync --group docs

# Serve locally (http://localhost:8000)
just docs-serve

# Build static site
just docs-build
```

## Installation

```bash
uv sync
```

## Usage

```bash
uv run python -m epml_da
```

## Development

### Available Commands

```bash
just install  # Install virtual environment and pre-commit hooks
just check    # Run all code quality checks (linting, formatting, type checking)
just test     # Run tests with pytest
just clean    # Clean generated files and caches
```

### Docker

```bash
just docker-build  # Build Docker image
just docker-run    # Run Docker container
```

## Git Workflow

This project uses a branch-based workflow:

- `main` - Production-ready code, protected branch
- `develop` - Development branch, integration of features
- `feature/*` - Feature branches for new functionality
- `bugfix/*` - Branches for bug fixes

### Working with branches:

1. Create a feature branch from `develop`:
   ```bash
   git checkout develop
   git pull origin develop
   git checkout -b feature/my-feature
   ```

2. Make your changes and commit:
   ```bash
   git add .
   git commit -m "feat: description of changes"
   ```

3. Merge back to `develop` when ready:
   ```bash
   git checkout develop
   git merge feature/my-feature
   ```

4. Periodically merge `develop` to `main` for releases

## DVC Data & Model Versioning

This project uses DVC for versioning data and ML models.

### Quick Start with DVC

1. **Pull data and models from remote storage:**
   ```bash
   just dvc-pull
   ```

2. **Reproduce the entire ML pipeline:**
   ```bash
   just dvc-repro
   ```

3. **View current metrics:**
   ```bash
   just dvc-metrics
   ```

4. **Compare with previous version:**
   ```bash
   just dvc-metrics-diff
   just dvc-params-diff
   ```

### Manual DVC Commands

```bash
# Download dataset
just dvc-data

# Run full pipeline (download → preprocess → train)
just dvc-repro

# View metrics
just dvc-metrics
just dvc-metrics-diff

# View parameters
just dvc-params
just dvc-params-diff

# Push/pull from remote storage
just dvc-push
just dvc-pull
```

### Reproducibility with Docker

Run the entire pipeline in Docker:

```bash
# Build image and run DVC pipeline
just docker-dvc-repro
```

This ensures complete reproducibility across different environments.

### Project Structure

```
.
├── data/
│   ├── raw/          # Raw data (tracked by DVC)
│   └── processed/    # Processed data (tracked by DVC)
├── models/           # Trained models (tracked by DVC)
├── scripts/          # Python scripts for pipeline stages
│   ├── download_data.py
│   ├── preprocess_data.py
│   └── train_model.py
├── dvc.yaml          # DVC pipeline definition
├── params.yaml       # Model hyperparameters
└── metrics.json      # Model metrics
```

## Experiment Tracking

### MLflow

```bash
# Setup MLflow
just mlflow-setup

# Run experiments
just mlflow-experiments

# View UI (http://localhost:5000)
just mlflow-ui
```

### ClearML

```bash
# Start ClearML Server (http://localhost:8080)
just clearml-up

# Train with ClearML tracking
just clearml-train-rf
just clearml-train-lr

# Run pipeline
just clearml-pipeline

# Stop server
just clearml-down
```

## Code Quality

This project uses:
- **Ruff** - Fast Python linter and formatter
- **MyPy** - Static type checker
- **Bandit** - Security issue scanner
- **Pre-commit hooks** - Automated checks before commits

All checks run automatically via pre-commit hooks and can be run manually with `just check`.

## Reports

- [HW2: DVC Data Versioning](HW2_REPORT.md)
- [HW3: MLflow Experiment Tracking](HW3_REPORT.md)
- [HW4: Airflow Orchestration](HW4_REPORT.md)
- [HW5: ClearML MLOps Platform](HW5_REPORT.md)
