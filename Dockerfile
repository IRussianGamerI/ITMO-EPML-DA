# Используем официальный Python 3.13 образ
FROM python:3.13-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Устанавливаем uv для управления зависимостями
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Копируем файлы зависимостей
COPY pyproject.toml ./
COPY uv.lock ./

# Устанавливаем зависимости проекта
RUN uv sync --frozen

# Копируем остальные файлы проекта
COPY . .

# Устанавливаем переменную окружения для использования виртуального окружения
ENV PATH="/app/.venv/bin:$PATH"

# Команда по умолчанию
CMD ["python", "-m", "epml_da"]
