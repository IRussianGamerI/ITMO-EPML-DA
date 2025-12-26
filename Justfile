# =============================================================================
# ⭐ DEFAULT
# =============================================================================
# If you run `just` you should get the options available, not a full install of the package

default:
    @just --list


# =============================================================================
# 🔍 CODE QUALITY & TESTING
# =============================================================================
# These commands check your code quality and run tests

# Run code quality tools
check:
    echo "🚀 Checking lock file consistency with 'pyproject.toml'"
    uv lock --locked
    echo "🚀 Linting, formatting, and type checking code"
    uv run pre-commit run -a
    echo "🚀 Checking for obsolete dependencies: Running deptry"
    uv run deptry .

# Test the code with pytest
test:
    echo "🚀 Testing code: Running pytest"
    uv run python -m pytest --doctest-modules





# =============================================================================
# 🏗️  DEVELOPMENT ENVIRONMENT SETUP
# =============================================================================
# These commands help you set up your development environment

# Install the virtual environment and install the pre-commit hooks
install:
    echo "🚀 Creating virtual environment using uv"
    .devcontainer/postCreateCommand.sh

# Clean generated files and caches
clean:
    rm -rf .pytest_cache .ruff_cache tmp notebooks/.quarto


# =============================================================================
# 📊 DVC DATA & MODEL VERSIONING
# =============================================================================
# These commands help you work with DVC for data and model versioning

# Download and prepare data
dvc-data:
    echo "📥 Downloading dataset"
    uv run python scripts/download_data.py

# Run full DVC pipeline (download, preprocess, train)
dvc-repro:
    echo "🔄 Reproducing DVC pipeline"
    uv run dvc repro

# Show current metrics
dvc-metrics:
    echo "📊 Current metrics"
    uv run dvc metrics show

# Compare metrics with previous version
dvc-metrics-diff:
    echo "📊 Metrics diff"
    uv run dvc metrics diff

# Show current params
dvc-params:
    echo "⚙️  Current params"
    uv run dvc params show

# Compare params with previous version
dvc-params-diff:
    echo "⚙️  Params diff"
    uv run dvc params diff

# Push data and models to remote storage
dvc-push:
    echo "⬆️  Pushing to DVC remote"
    uv run dvc push

# Pull data and models from remote storage
dvc-pull:
    echo "⬇️  Pulling from DVC remote"
    uv run dvc pull


# =============================================================================
# 🔬 MLFLOW EXPERIMENT TRACKING
# =============================================================================
# These commands help you work with MLflow for experiment tracking

# Initialize MLflow (create experiments and setup)
mlflow-setup:
    echo "Setting up MLflow"
    uv run python scripts/mlflow_setup.py

# Run MLflow UI to view experiments
mlflow-ui:
    echo "Starting MLflow UI (http://127.0.0.1:5000)"
    uv run mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5000

# Run all experiments (15+ different algorithms)
mlflow-experiments:
    echo "Running all ML experiments"
    uv run python scripts/run_experiments.py

# Compare experiments in terminal
mlflow-compare:
    echo "Comparing experiments"
    uv run mlflow experiments search
    uv run mlflow runs search --experiment-names "Heart Disease Classification"


# =============================================================================
# CLEARML EXPERIMENT TRACKING
# =============================================================================
# These commands help you work with ClearML for MLOps

# Start ClearML Server (Podman)
clearml-up:
    echo "Starting ClearML Server (http://localhost:8080)"
    podman compose -f clearml/docker-compose.yml up -d

# Stop ClearML Server
clearml-down:
    echo "Stopping ClearML Server"
    podman compose -f clearml/docker-compose.yml down

# View ClearML Server logs
clearml-logs:
    echo "ClearML Server logs"
    podman compose -f clearml/docker-compose.yml logs -f

# Check ClearML Server status
clearml-status:
    echo "ClearML Server status"
    podman compose -f clearml/docker-compose.yml ps

# Run ClearML Pipeline
clearml-pipeline:
    echo "Running ClearML ML Pipeline"
    uv run python scripts/clearml_pipeline.py --local

# Train model with ClearML tracking
clearml-train-rf:
    echo "Training Random Forest with ClearML tracking"
    uv run python scripts/train_model.py model=rf

# Train model with ClearML tracking
clearml-train-lr:
    echo "Training Logistic Regression with ClearML tracking"
    uv run python scripts/train_model.py model=lr


# =============================================================================
# 🐳 DOCKER
# =============================================================================
# These commands help you work with Docker containers

# Build Docker image
docker-build:
    echo "🐳 Building Docker image"
    docker build -t epml_da:latest .

# Run Docker container
docker-run:
    echo "🐳 Running Docker container"
    docker run --rm -it epml_da:latest

# Build and run Docker container
docker-test:
    echo "🐳 Building and testing Docker image"
    docker build -t epml_da:test .
    docker run --rm epml_da:test pytest

# Run DVC pipeline in Docker
docker-dvc-repro:
    echo "🐳 Running DVC pipeline in Docker"
    docker build -t epml_da:latest .
    docker run --rm -v $(pwd)/../.dvc_storage:/dvc_storage epml_da:latest uv run dvc repro

# Run MLflow experiments in Docker
docker-mlflow-experiments:
    echo "🐳 Running MLflow experiments in Docker"
    docker build -t epml_da:latest .
    docker run --rm -v $(pwd)/mlruns:/app/mlruns epml_da:latest uv run python scripts/run_experiments.py

# Run MLflow UI in Docker
docker-mlflow-ui:
    echo "🐳 Starting MLflow UI in Docker (http://127.0.0.1:5000)"
    docker run --rm -p 5000:5000 -v $(pwd)/mlruns:/app/mlruns epml_da:latest uv run mlflow ui --host 0.0.0.0 --port 5000 --backend-store-uri /app/mlruns


# =============================================================================
# DOCUMENTATION
# =============================================================================
# These commands help you work with project documentation

# Serve documentation locally (http://localhost:8000)
docs-serve:
    echo "Starting documentation server (http://localhost:8000)"
    uv run --group docs mkdocs serve

# Build documentation
docs-build:
    echo "Building documentation"
    uv run --group docs mkdocs build

# Deploy documentation to GitHub Pages (manual)
docs-deploy:
    echo "Deploying documentation to GitHub Pages"
    uv run --group docs mkdocs gh-deploy --force
