# Отчет по ДЗ 6: Документация и отчеты

**Студент:** Лев Барабанщиков
**Дата:** 26 декабря 2025

---

## Содержание

1. [Техническая документация](#техническая-документация)
2. [Публикация на GitHub Pages](#публикация-на-github-pages)
3. [Отчеты об экспериментах](#отчеты-об-экспериментах)
4. [Воспроизводимость](#воспроизводимость)
5. [Инструкция по воспроизведению](#инструкция-по-воспроизведению)

---

## Техническая документация

### Выбор инструмента: MkDocs + Material

Для создания документации выбран **MkDocs** с темой **Material** по следующим причинам:

- Простота использования (Markdown)
- Современный дизайн с поддержкой тёмной/светлой темы
- Встроенный поиск
- Поддержка Mermaid диаграмм
- Автодокументация из docstrings (mkdocstrings)
- Простая интеграция с GitHub Pages

### Структура документации

```
docs/
├── index.md                    # Главная страница
├── getting-started/
│   ├── installation.md         # Установка
│   ├── quickstart.md           # Быстрый старт
│   └── configuration.md        # Конфигурация
├── user-guide/
│   ├── dvc-pipeline.md         # Работа с DVC
│   ├── mlflow-tracking.md      # MLflow трекинг
│   ├── clearml-integration.md  # ClearML интеграция
│   └── airflow-orchestration.md # Airflow оркестрация
├── api/
│   └── reference.md            # API референс
├── experiments/
│   ├── index.md                # Обзор экспериментов
│   ├── hw2-report.md           # Отчёт ДЗ2
│   ├── hw3-report.md           # Отчёт ДЗ3
│   ├── hw4-report.md           # Отчёт ДЗ4
│   └── hw5-report.md           # Отчёт ДЗ5
└── development/
    ├── contributing.md         # Руководство для разработчиков
    └── code-quality.md         # Стандарты кода
```

### Конфигурация MkDocs

```yaml
# mkdocs.yml
site_name: EPML_DA Documentation
site_url: https://irussiangameri.github.io/EPML_DA/

theme:
  name: material
  palette:
    - scheme: default
      toggle:
        icon: material/brightness-7
    - scheme: slate
      toggle:
        icon: material/brightness-4
  features:
    - navigation.tabs
    - navigation.sections
    - search.suggest
    - content.code.copy

plugins:
  - search
  - mkdocstrings:
      handlers:
        python:
          options:
            show_source: true

markdown_extensions:
  - pymdownx.highlight
  - pymdownx.superfences:
      custom_fences:
        - name: mermaid
          class: mermaid
  - admonition
  - tables
```

### Зависимости

Добавлены в `pyproject.toml`:

```toml
[dependency-groups]
docs = [
    "mkdocs>=1.6.0",
    "mkdocs-material>=9.5.0",
    "mkdocstrings[python]>=0.27.0",
    "mkdocs-gen-files>=0.5.0",
    "mkdocs-literate-nav>=0.6.0",
    "mkdocs-section-index>=0.3.0",
]
```

---

## Публикация на GitHub Pages

### GitHub Actions Workflow

Создан файл `.github/workflows/docs.yml`:

```yaml
name: Deploy Documentation

on:
  push:
    branches: [main, develop]
    paths:
      - 'docs/**'
      - 'mkdocs.yml'
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
      - uses: astral-sh/setup-uv@v4

      - name: Install dependencies
        run: uv sync --group docs

      - name: Build documentation
        run: uv run mkdocs build --strict

      - uses: actions/upload-pages-artifact@v3
        with:
          path: ./site

  deploy:
    if: github.ref == 'refs/heads/main'
    environment:
      name: github-pages
    runs-on: ubuntu-latest
    needs: build
    steps:
      - uses: actions/deploy-pages@v4
```

### Автоматическое обновление

Документация автоматически обновляется при:
- Push в `main`, `develop` или `feature/docs*`
- Изменениях в `docs/` или `mkdocs.yml`
- Ручном запуске workflow

Деплой на GitHub Pages происходит при push в `main` или `feature/docs*`.

---

## Отчеты об экспериментах

### Структура отчётов

Все отчёты о домашних заданиях доступны в документации:

| ДЗ | Тема | Файл |
|----|------|------|
| HW2 | DVC Data Versioning | `docs/experiments/hw2-report.md` |
| HW3 | MLflow Experiment Tracking | `docs/experiments/hw3-report.md` |
| HW4 | Airflow Orchestration | `docs/experiments/hw4-report.md` |
| HW5 | ClearML MLOps Platform | `docs/experiments/hw5-report.md` |

### Содержание отчётов

Каждый отчёт включает:
- Обзор задания
- Используемые инструменты
- Архитектура решения (с Mermaid диаграммами)
- Результаты экспериментов
- Команды для воспроизведения
- Ссылки на полные отчёты

### Сравнительные таблицы

| Модель | Accuracy | F1-Score | Precision | Recall |
|--------|----------|----------|-----------|--------|
| Random Forest | 0.8852 | 0.8814 | 0.8387 | 0.9286 |
| Logistic Regression | 0.8689 | 0.8667 | 0.8125 | 0.9286 |

---

## Воспроизводимость

### Команды в Justfile

```bash
# Локальный просмотр документации
just docs-serve

# Сборка документации
just docs-build

# Ручной деплой на GitHub Pages
just docs-deploy
```

### Инструкции в документации

- **Installation Guide** - пошаговая установка проекта
- **Quick Start** - первые шаги
- **Configuration** - настройка всех инструментов
- **User Guides** - подробные руководства по каждому инструменту

---

## Инструкция по воспроизведению

### 1. Клонирование репозитория

```bash
git clone https://github.com/IRussianGamerI/ITMO-EPML-DA.git
cd EPML_DA
```

### 2. Установка зависимостей

```bash
# Основные зависимости
uv sync

# Зависимости для документации
uv sync --group docs
```

### 3. Локальный просмотр документации

```bash
just docs-serve
# Открыть http://localhost:8000
```

### 4. Сборка документации

```bash
just docs-build
# Результат в директории site/
```

### 5. Публикация (автоматическая)

При push в `main`:
1. GitHub Actions запускает build
2. Документация публикуется на GitHub Pages
3. Доступна по адресу: https://irussiangameri.github.io/EPML_DA/

---

## Созданные файлы

```
EPML_DA/
├── docs/
│   ├── index.md
│   ├── getting-started/
│   │   ├── installation.md
│   │   ├── quickstart.md
│   │   └── configuration.md
│   ├── user-guide/
│   │   ├── dvc-pipeline.md
│   │   ├── mlflow-tracking.md
│   │   ├── clearml-integration.md
│   │   └── airflow-orchestration.md
│   ├── api/
│   │   └── reference.md
│   ├── experiments/
│   │   ├── index.md
│   │   ├── hw2-report.md
│   │   ├── hw3-report.md
│   │   ├── hw4-report.md
│   │   └── hw5-report.md
│   └── development/
│       ├── contributing.md
│       └── code-quality.md
├── mkdocs.yml
├── .github/workflows/docs.yml
├── pyproject.toml (обновлён)
├── Justfile (обновлён)
├── README.md (обновлён)
└── HW6_REPORT.md
```

---

## Заключение

Реализована полноценная система документации проекта:

1. **MkDocs + Material** - современная техническая документация
2. **GitHub Actions** - автоматическая публикация
3. **GitHub Pages** - хостинг документации
4. **Структурированные отчёты** - все ДЗ в едином формате
5. **Команды в Justfile** - простое управление документацией

Документация доступна по адресу: **https://irussiangameri.github.io/EPML_DA/**
