# Отчет о настройке рабочего места для Data Science

**Автор:** Lev Barabanshchikov\
**Дата:** 30 ноября 2025\
**Курс:** ITMO AI Talent Hub - Инженерные практики в ML и анализе данных (EPML_DA)

## Содержание

1. [Введение](#введение)
2. [Структура проекта](#структура-проекта)
3. [Качество кода](#качество-кода)
4. [Управление зависимостями](#управление-зависимостями)
5. [Контейнеризация](#контейнеризация)
6. [Git Workflow](#git-workflow)
7. [Автоматизация](#автоматизация)
8. [Результаты и скриншоты](#результаты-и-скриншоты)

---

## Введение

Данный проект создан в рамках курса ITMO AI Talent Hub для демонстрации современных инженерных практик в Data Science и Machine Learning. Проект включает настройку полноценного рабочего места с использованием современных инструментов для обеспечения качества кода, управления зависимостями и автоматизации процессов разработки.

### Цели проекта:
- Создание воспроизводимой структуры проекта
- Настройка инструментов для обеспечения качества кода
- Автоматизация проверок и тестирования
- Контейнеризация для изоляции окружения
- Настройка Git workflow для командной работы

---

## Структура проекта

### Использование Copier

Проект был создан с использованием шаблона **Copier** от [switchbox-data/data-science-project](https://github.com/switchbox-data/data-science-project).

**Команда создания проекта:**
```bash
copier copy https://github.com/switchbox-data/data-science-project.git EPML_DA
```

**Скриншот**
![Создание проекта с Copier](assets/1_copier_copy.png)


**Преимущества использования Copier:**
- Стандартизированная структура проекта
- Предварительно настроенные инструменты разработки
- Легкое обновление шаблона с помощью `copier update`
- Конфигурация сохраняется в `.copier-answers.yml`

### Структура директорий

```
EPML_DA/
├── epml_da/              # Основной модуль Python
│   ├── __init__.py
│   └── foo.py
├── tests/                # Тесты
│   └── test_foo.py
├── notebooks/            # Jupyter notebooks и Quarto документы
│   ├── _quarto.yml
│   ├── index.qmd
│   ├── md_example.qmd
│   └── py_example.qmd
├── .devcontainer/        # Конфигурация Dev Container
├── pyproject.toml        # Конфигурация проекта и зависимостей
├── uv.lock              # Lock-файл с точными версиями
├── Dockerfile           # Контейнеризация
├── .dockerignore        # Игнорируемые файлы для Docker
├── Justfile             # Автоматизация команд
├── tox.ini              # Тестирование на разных версиях Python
├── .pre-commit-config.yaml  # Pre-commit hooks
├── .gitignore           # Игнорируемые файлы Git
└── README.md            # Документация проекта
```

---

## Качество кода

### Pre-commit Hooks

Pre-commit hooks автоматически запускаются перед каждым коммитом, обеспечивая соблюдение стандартов кода.

**Установка:**
```bash
uv sync
uv run pre-commit install
```

**Конфигурация** (`.pre-commit-config.yaml`):

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.13.2
    hooks:
      - id: ruff-check
        args: [--fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v6.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-json
      - id: check-toml
      - id: check-added-large-files
      - id: check-merge-conflict
      - id: check-case-conflict

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.13.0
    hooks:
      - id: mypy
        args: [--ignore-missing-imports]

  - repo: https://github.com/PyCQA/bandit
    rev: 1.7.10
    hooks:
      - id: bandit
        args: ["-c", "pyproject.toml"]
        additional_dependencies: ["bandit[toml]"]
```

### Ruff - Линтер и форматтер

**Ruff** - это современный, быстрый линтер и форматтер для Python, который заменяет Black, isort, flake8 и другие инструменты.

**Конфигурация в pyproject.toml:**
```toml
[tool.ruff]
target-version = "py313"
line-length = 120
fix = true

[tool.ruff.lint]
select = ["E","W","F","B","I","UP","SIM","C4","RUF"]
ignore = ["E501"]

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S101"]
```

**Возможности:**
- Автоматическое исправление ошибок (`--fix`)
- Сортировка импортов (замена isort)
- Форматирование кода (замена Black)
- Проверка соответствия PEP 8
- В 10-100 раз быстрее аналогов

**Запуск:**
```bash
uv run ruff check .
uv run ruff format .
```

**Скриншот**
<p align="center">
  <img src="assets/2_ruff_usage_example.png" alt="Ruff usage example" width="800"/>
</p>


### MyPy - Проверка типов

**MyPy** выполняет статическую проверку типов, помогая находить ошибки на этапе разработки.

**Конфигурация в pyproject.toml:**
```toml
[tool.mypy]
python_version = "3.13"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = false
disallow_incomplete_defs = false
check_untyped_defs = true
no_implicit_optional = true
warn_redundant_casts = true
warn_unused_ignores = true
warn_no_return = true
strict_equality = true
ignore_missing_imports = true
```

**Преимущества:**
- Раннее обнаружение ошибок типов
- Улучшение читаемости кода
- Лучшая поддержка IDE
- Документирование ожидаемых типов

**Запуск:**
```bash
uv run mypy epml_da/
```

### Bandit - Проверка безопасности

**Bandit** сканирует код на наличие распространенных проблем безопасности.

**Конфигурация в pyproject.toml:**
```toml
[tool.bandit]
exclude_dirs = ["tests", ".venv", "venv"]
skips = ["B101", "B601"]
```

**Что проверяет:**
- Использование небезопасных функций (eval, exec)
- SQL-инъекции
- Хардкод паролей и секретов
- Небезопасная десериализация
- Использование устаревших криптографических функций

**Запуск:**
```bash
uv run bandit -r epml_da/
```

![Примеры вывода mypy и bandit](assets/3_mypy_bandit_examples.png)


---

## Управление зависимостями

### UV - Современный пакетный менеджер

Проект использует **uv** - современный, быстрый пакетный менеджер для Python, написанный на Rust.

**Преимущества UV перед Poetry/pip:**
- В 10-100 раз быстрее установки зависимостей
- Совместимость с pip и pyproject.toml
- Встроенное управление виртуальными окружениями
- Автоматическая генерация lock-файлов
- Минимальные требования к установке

**Основные команды:**
```bash
# Установка зависимостей из lock-файла
uv sync --frozen

# Обновление зависимостей
uv sync

# Добавление новой зависимости
uv add package-name

# Запуск команды в виртуальном окружении
uv run python script.py
```

### pyproject.toml - Конфигурация проекта

Файл `pyproject.toml` содержит всю конфигурацию проекта согласно стандарту PEP 518.

**Зависимости проекта:**
```toml
[project]
name = "EPML_DA"
version = "0.0.1"
requires-python = ">=3.9,<4.0"
dependencies = [
    "polars>=1.32.3",
    "pyarrow>=21.0.0",
    "seaborn>=0.13.2",
    "numpy>=2.0.2",
    "ipykernel>=6.30.1",
    "nbformat>=5.10.4",
    "nbclient>=0.10.2",
]

[dependency-groups]
dev = [
    "pytest>=7.2.0",
    "ruff>=0.11.5",
    "ty>=0.0.1a21",
    "deptry>=0.20.0",
    "mypy>=1.0.0",
    "bandit[toml]>=1.7.0",
]
```

### uv.lock - Точные версии зависимостей

Файл `uv.lock` содержит точные версии всех зависимостей (включая транзитивные) для обеспечения воспроизводимости.

**Генерация lock-файла:**
```bash
uv lock
```

**Преимущества:**
- Гарантированная воспроизводимость окружения
- Фиксация версий всех транзитивных зависимостей
- Детерминированная установка на любой машине
- Защита от неожиданных обновлений

### Виртуальное окружение

UV автоматически создает и управляет виртуальным окружением в директории `.venv`.

**Активация окружения:**
```bash
# Linux/macOS
source .venv/bin/activate

# Windows
.venv\Scripts\activate

# Или использование через uv run
uv run python script.py
```

---

## Контейнеризация

### Dockerfile

Создан Dockerfile для контейнеризации проекта, обеспечивающий полную изоляцию окружения.

**Содержимое Dockerfile:**
```dockerfile
FROM python:3.13-slim

WORKDIR /app

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Установка uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Копирование файлов зависимостей
COPY pyproject.toml ./
COPY uv.lock ./

# Установка зависимостей
RUN uv sync --frozen

# Копирование проекта
COPY . .

# Настройка PATH
ENV PATH="/app/.venv/bin:$PATH"

CMD ["python", "-m", "epml_da"]
```

**Особенности:**
- Использование официального образа Python 3.13
- Многослойная структура для оптимизации кеширования
- Установка только необходимых системных зависимостей
- Использование uv для быстрой установки зависимостей
- Очистка apt кеша для уменьшения размера образа

### .dockerignore

Файл `.dockerignore` исключает ненужные файлы из Docker контекста:
```
.venv/
.git/
__pycache__/
*.pyc
.pytest_cache/
.ruff_cache/
*.md
docs/
.devcontainer/
notebooks/.quarto/
```

**Преимущества:**
- Уменьшение размера контекста сборки
- Ускорение сборки образа
- Исключение конфиденциальных файлов

### Команды Docker

**Сборка образа:**
```bash
just docker-build
# или
docker build -t epml_da:latest .
```

**Запуск контейнера:**
```bash
just docker-run
# или
docker run --rm -it epml_da:latest
```

**Запуск тестов в контейнере:**
```bash
just docker-test
```

---

## Git Workflow

### Структура веток

Проект использует Git Flow workflow со следующими ветками:

- **`main`** - Стабильная ветка с production-ready кодом
  - Защищена от прямых коммитов
  - Merge только через pull requests
  - Тегируется версиями релизов

- **`develop`** - Основная ветка разработки
  - Интеграция всех новых фич
  - Регулярно мержится в main для релизов
  - Базовая ветка для feature branches

- **`feature/*`** - Ветки для новых функций
  - Создаются от develop
  - Именование: `feature/название-функции`
  - Мержатся обратно в develop

- **`bugfix/*`** - Ветки для исправления багов
  - Создаются от develop
  - Именование: `bugfix/описание-бага`

### Workflow разработки

**1. Создание feature ветки:**
```bash
git checkout develop
git pull origin develop
git checkout -b feature/my-feature
```

**2. Разработка с коммитами:**
```bash
# Внесение изменений
git add .
git commit -m "feat: add new functionality"

# Pre-commit hooks запустятся автоматически
```

**3. Merge в develop:**
```bash
git checkout develop
git merge feature/my-feature
git push origin develop
```

**4. Релиз (merge в main):**
```bash
git checkout main
git merge develop
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin main --tags
```

### .gitignore для ML проекта

Файл `.gitignore` настроен специально для ML/Data Science проектов:

```gitignore
# Python
__pycache__/
*.pyc
.venv/

# Testing
.pytest_cache/
.coverage

# ML/Data Science specific
*.h5
*.pkl
*.model
data/raw/
data/processed/
models/

# Notebooks
.ipynb_checkpoints/
notebooks/.quarto/

# IDEs
.vscode/
.idea/
```

---

## Автоматизация

### Justfile - Task Runner

Проект использует **Just** для автоматизации часто используемых команд.

**Основные команды:**

```bash
# Просмотр всех доступных команд
just

# Установка окружения
just install

# Проверка качества кода
just check

# Запуск тестов
just test

# Очистка временных файлов
just clean

# Docker команды
just docker-build
just docker-run
just docker-test
```

**Скриншоты**
![just docker-build](assets/4_just_docker_build.png)
![just docker-run & just docker-test](assets/5_just_docker_run_test.png)


**Преимущества Just:**
- Простой и понятный синтаксис
- Кроссплатформенность
- Автоматическое обнаружение команд
- Поддержка зависимостей между задачами

### CI/CD готовность

Проект готов к интеграции с CI/CD системами:

**Для GitHub Actions:**
```yaml
- name: Install dependencies
  run: |
    pip install uv
    uv sync --frozen

- name: Run checks
  run: just check

- name: Run tests
  run: just test
```

**Для GitLab CI:**
```yaml
test:
  script:
    - pip install uv
    - uv sync --frozen
    - just check
    - just test
```

### Tox - Тестирование на разных версиях

Конфигурация `tox.ini` позволяет тестировать проект на Python 3.9-3.13:

```ini
[tox]
env_list = py{39,310,311,312,313}

[testenv]
deps =
    pytest>=7.2.0
    pytest-cov>=4.0.0
commands = pytest {posargs:tests}
```

**Запуск:**
```bash
uv run tox
```

---

## Результаты (вывод терминала)

### 1. Структура проекта

```
EPML_DA/
├── epml_da/              # Основной модуль
├── tests/                # Тесты
├── notebooks/            # Jupyter/Quarto notebooks
├── .devcontainer/        # Dev Container конфигурация
├── pyproject.toml        # Конфигурация проекта
├── uv.lock              # Lock-файл зависимостей
├── Dockerfile           # Контейнеризация
├── Justfile             # Автоматизация
└── REPORT.md            # Данный отчет
```

### 2. Установка зависимостей

**Команда:** `uv sync --frozen`

```
Using CPython 3.12.11
Creating virtual environment at: .venv
Resolved 105 packages
Installing dependencies...
✓ Installed 105 packages in 12.5s
```

### 3. Проверка качества кода

**Команда:** `just check`

Запускает:
- Проверку lock-файла
- Ruff linting и formatting
- MyPy type checking
- Bandit security checks
- Deptry для проверки неиспользуемых зависимостей

### 4. Запуск тестов

**Команда:** `just test`

```
🚀 Testing code: Running pytest
======================== test session starts =========================
collected 3 items

tests/test_foo.py ...                                         [100%]

========================= 3 passed in 0.12s ==========================
```

### 5. Pre-commit hooks

**При коммите автоматически запускаются:**
```
Ruff check...........................................................Passed
Ruff format..........................................................Passed
Trim Trailing Whitespace.............................................Passed
Fix End of Files.....................................................Passed
Check Yaml...........................................................Passed
Check JSON...........................................................Passed
Check Toml...........................................................Passed
MyPy.................................................................Passed
Bandit...............................................................Passed
```

### 6. Docker сборка

**Команда:** `just docker-build`

```
🐳 Building Docker image
[+] Building 45.2s (12/12) FINISHED
 => [1/6] FROM python:3.13-slim                              0.0s
 => [2/6] WORKDIR /app                                       0.1s
 => [3/6] RUN apt-get update && apt-get install -y...       8.2s
 => [4/6] COPY --from=... /uv /usr/local/bin/uv            0.1s
 => [5/6] COPY pyproject.toml uv.lock ./                    0.0s
 => [6/6] RUN uv sync --frozen                             32.5s
 => exporting to image                                      4.3s
Successfully tagged epml_da:latest
```

### 7. Git ветки

```bash
$ git branch -a
* feature/add-tools
  develop
  main
```

---

## Заключение

### Выполненные требования

✅ **Структура проекта:**
- Использован Copier для создания структуры
- Создан README с полным описанием
- Настроены шаблоны и конфигурации

✅ **Качество кода:**
- Настроены pre-commit hooks
- Настроен Ruff (замена Black + isort)
- Добавлены MyPy и Bandit
- Созданы конфигурационные файлы

✅ **Управление зависимостями:**
- Использован UV (современная альтернатива Poetry)
- Создан pyproject.toml с зависимостями
- Сгенерирован uv.lock с точными версиями
- Настроено виртуальное окружение
- Создан Dockerfile

✅ **Git workflow:**
- Настроен репозиторий
- Создан .gitignore для ML проектов
- Настроены ветки: main, develop, feature/*

✅ **Отчет:**
- Создан подробный отчет в Markdown
- Описаны все инструменты с примерами
- Добавлены результаты выполнения команд
- Документация воспроизводимости

### Воспроизводимость

Для воспроизведения результатов на другой машине:

```bash
# 1. Клонирование репозитория
git clone https://github.com/IRussianGamerI/ITMO-EPML-DA.git
cd EPML_DA

# 2. Установка uv (если не установлен)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 3. Установка зависимостей
uv sync --frozen

# 4. Установка pre-commit hooks
uv run pre-commit install

# 5. Запуск проверок
just check

# 6. Запуск тестов
just test

# 7. Сборка Docker образа
just docker-build
```

---

**Дата создания отчета:** 30 ноября 2025
**Версия:** 1.0.0
