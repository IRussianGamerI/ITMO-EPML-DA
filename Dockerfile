# Используем официальный Python 3.13 образ (slim версия для меньшего размера)
FROM python:3.13-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Устанавливаем переменные окружения для оптимизации Python
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

# Устанавливаем системные зависимости для научных библиотек
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

# Устанавливаем uv для управления зависимостями
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Копируем файлы манифеста зависимостей (изменяются редко)
COPY pyproject.toml uv.lock ./

# Копируем README и исходный код для сборки пакета
COPY README.md ./
COPY epml_da ./epml_da

# Устанавливаем зависимости проекта
# --frozen: использовать точные версии из lock-файла
# --no-dev: не устанавливать dev-зависимости
RUN uv sync --frozen --no-cache --no-dev

# Копируем DVC конфигурацию и скрипты
COPY .dvc ./.dvc
COPY .dvcignore ./
COPY dvc.yaml dvc.lock params.yaml ./
COPY scripts ./scripts

# Копируем MLflow конфигурацию
COPY mlflow_config.yaml ./

# Создаем директорию для MLflow данных
RUN mkdir -p /app/mlruns

# Устанавливаем переменную окружения для использования виртуального окружения
ENV PATH="/app/.venv/bin:$PATH"

# Expose порт для MLflow UI
EXPOSE 5000

# Команда по умолчанию - запуск DVC pipeline
CMD ["uv", "run", "dvc", "repro"]
