# Code Quality

Стандарты качества кода и инструменты для их обеспечения.

## Инструменты

| Инструмент | Назначение |
|------------|------------|
| **Ruff** | Линтинг и форматирование |
| **MyPy** | Статическая типизация |
| **Bandit** | Security анализ |
| **Pre-commit** | Автоматические проверки |

## Ruff

### Конфигурация

```toml title="pyproject.toml"
[tool.ruff]
target-version = "py313"
line-length = 120
fix = true

[tool.ruff.lint]
select = ["E","W","F","B","I","UP","SIM","C4","RUF"]
ignore = [
    "E501",    # line too long (handled by formatter)
    "RUF001",  # ambiguous unicode (cyrillic)
    "RUF002",  # ambiguous unicode in docstring
    "RUF003",  # ambiguous unicode in comment
]
```

### Правила

- **E** - pycodestyle errors
- **W** - pycodestyle warnings
- **F** - pyflakes
- **B** - flake8-bugbear
- **I** - isort
- **UP** - pyupgrade
- **SIM** - flake8-simplify
- **C4** - flake8-comprehensions
- **RUF** - Ruff-specific rules

### Команды

```bash
# Проверка
uv run ruff check .

# Исправление
uv run ruff check --fix .

# Форматирование
uv run ruff format .
```

## MyPy

### Конфигурация

```toml title="pyproject.toml"
[tool.mypy]
python_version = "3.13"
warn_return_any = true
warn_unused_configs = true
check_untyped_defs = true
no_implicit_optional = true
warn_redundant_casts = true
strict_equality = true
ignore_missing_imports = true
```

### Использование типов

```python
from typing import Any

def process_data(
    data: list[dict[str, Any]],
    threshold: float = 0.5
) -> tuple[np.ndarray, np.ndarray]:
    """Process data with type hints."""
    ...
```

### Команды

```bash
uv run mypy epml_da/ scripts/
```

## Bandit

### Конфигурация

```toml title="pyproject.toml"
[tool.bandit]
exclude_dirs = ["tests", ".venv", "venv"]
skips = ["B101", "B601"]
```

### Команды

```bash
uv run bandit -r epml_da/ scripts/
```

## Pre-commit

### Конфигурация

```yaml title=".pre-commit-config.yaml"
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.11.5
    hooks:
      - id: ruff-check
        args: [--fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v5.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-json
      - id: check-toml

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.15.0
    hooks:
      - id: mypy

  - repo: https://github.com/PyCQA/bandit
    rev: 1.8.3
    hooks:
      - id: bandit
```

### Команды

```bash
# Установка hooks
just install
# или
pre-commit install

# Запуск на всех файлах
pre-commit run --all-files

# Обновление hooks
pre-commit autoupdate
```

## Общая проверка

```bash
# Все проверки одной командой
just check
```

Это запустит:
1. `ruff check` - линтинг
2. `ruff format --check` - проверка форматирования
3. `mypy` - проверка типов
4. `bandit` - security

## Best Practices

### Именование

```python
# Переменные - snake_case
user_data = {}
max_iterations = 100

# Классы - PascalCase
class DataProcessor:
    pass

# Константы - UPPER_SNAKE_CASE
MAX_RETRIES = 3
DEFAULT_TIMEOUT = 30
```

### Импорты

```python
# Стандартная библиотека
import os
from pathlib import Path

# Сторонние библиотеки
import numpy as np
import pandas as pd

# Локальные импорты
from epml_da.mlflow_utils import MLflowExperiment
```

### Type Hints

```python
# Простые типы
def greet(name: str) -> str:
    return f"Hello, {name}"

# Коллекции
def process(items: list[int]) -> dict[str, float]:
    ...

# Optional
def fetch(url: str, timeout: float | None = None) -> bytes:
    ...
```

### Docstrings

Используйте Google style для всех публичных функций и классов.
