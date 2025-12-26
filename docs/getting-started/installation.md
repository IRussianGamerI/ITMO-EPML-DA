# Установка

## Требования

- Python 3.10+
- [uv](https://github.com/astral-sh/uv) - пакетный менеджер
- [just](https://github.com/casey/just) - command runner
- Git
- Docker/Podman (для ClearML Server)

## Установка uv

=== "macOS/Linux"

    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

=== "Windows"

    ```powershell
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    ```

## Установка just

=== "macOS"

    ```bash
    brew install just
    ```

=== "Linux"

    ```bash
    cargo install just
    # или
    sudo apt install just
    ```

=== "Windows"

    ```powershell
    winget install Casey.Just
    ```

## Клонирование репозитория

```bash
git clone https://github.com/IRussianGamerI/ITMO-EPML-DA.git
cd EPML_DA
```

## Установка зависимостей

```bash
# Установка основных зависимостей
uv sync

# Установка dev зависимостей
uv sync --group dev

# Установка зависимостей для документации
uv sync --group docs
```

## Настройка pre-commit hooks

```bash
just install
```

Это установит pre-commit hooks для автоматической проверки кода перед коммитом.

## Проверка установки

```bash
# Запуск тестов
just test

# Проверка качества кода
just check

# Запуск ML pipeline
just dvc-repro
```

## Следующие шаги

- [Быстрый старт](quickstart.md) - первые шаги с проектом
- [Конфигурация](configuration.md) - настройка инструментов
