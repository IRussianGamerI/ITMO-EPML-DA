# Используем официальный Python 3.13 образ (slim версия для меньшего размера)
FROM python:3.13-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Устанавливаем переменные окружения для оптимизации Python
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

# Устанавливаем uv для управления зависимостями
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Копируем файлы манифеста зависимостей (изменяются редко)
COPY pyproject.toml uv.lock ./

# Копируем README и исходный код для сборки пакета
COPY README.md ./
COPY epml_da ./epml_da

# Устанавливаем зависимости проекта
# --frozen: использовать точные версии из lock-файла
# --no-dev: не устанавливать dev-зависимости (раскомментируйте если нужно)
RUN uv sync --frozen --no-cache

# Копируем остальные файлы проекта (tests, notebooks и т.д.)
COPY . .

# Устанавливаем переменную окружения для использования виртуального окружения
ENV PATH="/app/.venv/bin:$PATH"

# Команда по умолчанию
CMD ["python", "-m", "epml_da"]
