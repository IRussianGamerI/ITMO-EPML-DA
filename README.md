# EPML_DA

This is a repository for ITMO AI Talent Hub's course about Engineering Practices in Machine Learning and Data Analysis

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

## Code Quality

This project uses:
- **Ruff** - Fast Python linter and formatter
- **MyPy** - Static type checker
- **Bandit** - Security issue scanner
- **Pre-commit hooks** - Automated checks before commits

All checks run automatically via pre-commit hooks and can be run manually with `just check`.
