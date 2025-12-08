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
