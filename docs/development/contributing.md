# Contributing Guide

Руководство для разработчиков по внесению изменений в проект.

## Git Workflow

### Ветки

- `main` - production-ready код
- `develop` - интеграция фич
- `feature/*` - новая функциональность
- `bugfix/*` - исправления багов

### Создание feature branch

```bash
git checkout develop
git pull origin develop
git checkout -b feature/my-feature
```

### Коммиты

Используйте [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

**Типы:**

| Type | Описание |
|------|----------|
| `feat` | Новая функциональность |
| `fix` | Исправление бага |
| `docs` | Документация |
| `style` | Форматирование |
| `refactor` | Рефакторинг |
| `test` | Тесты |
| `chore` | Прочее |

**Примеры:**

```bash
git commit -m "feat(dvc): add data preprocessing stage"
git commit -m "fix(mlflow): correct metric logging"
git commit -m "docs: update installation guide"
```

### Pull Request

1. Push ветку:
   ```bash
   git push origin feature/my-feature
   ```

2. Создайте PR в GitHub

3. Дождитесь прохождения CI checks

4. Запросите review

5. После approve - merge в develop

## Настройка окружения

```bash
# Клонирование
git clone https://github.com/IRussianGamerI/ITMO-EPML-DA.git
cd EPML_DA

# Установка зависимостей
uv sync --group dev

# Установка pre-commit hooks
just install
```

## Pre-commit Hooks

Автоматически запускаются перед коммитом:

- **ruff** - линтинг и форматирование
- **mypy** - проверка типов
- **bandit** - security checks
- **trailing whitespace** - удаление пробелов
- **end-of-file-fixer** - пустая строка в конце

Ручной запуск:

```bash
just check
# или
pre-commit run --all-files
```

## Тестирование

```bash
# Запуск всех тестов
just test

# Конкретный файл
uv run pytest tests/test_foo.py -v

# С coverage
uv run pytest --cov=epml_da --cov-report=html
```

## Структура кода

```
epml_da/
├── __init__.py
├── __main__.py         # Entry point
├── mlflow_utils.py     # MLflow utilities
├── clearml_utils.py    # ClearML utilities
└── foo.py              # Example module

scripts/
├── download_data.py
├── preprocess_data.py
├── train_model.py
└── clearml_pipeline.py
```

## Документация

### Docstrings

Используйте Google style:

```python
def train_model(X: np.ndarray, y: np.ndarray, **params) -> BaseEstimator:
    """Train a machine learning model.

    Args:
        X: Feature matrix of shape (n_samples, n_features).
        y: Target vector of shape (n_samples,).
        **params: Additional parameters for the model.

    Returns:
        Trained model instance.

    Raises:
        ValueError: If X and y have incompatible shapes.

    Example:
        >>> model = train_model(X_train, y_train, n_estimators=100)
    """
```

### Обновление документации

```bash
# Локальный просмотр
just docs-serve

# Сборка
just docs-build
```

## Code Review Checklist

- [ ] Код следует style guide
- [ ] Добавлены тесты
- [ ] Обновлена документация
- [ ] CI checks пройдены
- [ ] Нет секретов в коде
- [ ] Commit messages осмысленные
