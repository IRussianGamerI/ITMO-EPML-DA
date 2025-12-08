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
