"""Скрипт для инициализации MLflow tracking."""

import argparse
from pathlib import Path

import mlflow
import yaml


def setup_mlflow(config_path: Path = Path("mlflow_config.yaml")) -> None:
    """Инициализация MLflow с настройками из конфигурации."""
    with open(config_path) as f:
        config = yaml.safe_load(f)

    tracking_config = config["tracking"]
    experiments_config = config["experiments"]

    # Настройка tracking URI (SQLite)
    tracking_uri = tracking_config["uri"]
    mlflow.set_tracking_uri(tracking_uri)
    print(f"✓ MLflow tracking URI установлен: {tracking_uri}")

    # Создание артефактной директории, если она локальная
    artifact_location = tracking_config["artifact_location"]
    if artifact_location.startswith("."):
        Path(artifact_location).mkdir(exist_ok=True)
        print(f"✓ Директория для артефактов создана: {artifact_location}")

    # Создание экспериментов
    for _exp_key, exp_config in experiments_config.items():
        exp_name = exp_config["name"]
        exp_tags = exp_config.get("tags", {})

        # Добавляем описание в теги (современный способ)
        if "description" in exp_config:
            exp_tags["mlflow.note.content"] = exp_config["description"]

        try:
            experiment = mlflow.get_experiment_by_name(exp_name)
            if experiment:
                print(f"✓ Эксперимент '{exp_name}' уже существует (ID: {experiment.experiment_id})")
            else:
                experiment_id = mlflow.create_experiment(
                    name=exp_name,
                    artifact_location=artifact_location,
                    tags=exp_tags,
                )
                print(f"✓ Создан эксперимент '{exp_name}' (ID: {experiment_id})")
        except Exception as e:
            print(f"⚠ Ошибка при создании эксперимента '{exp_name}': {e}")

    print("\n" + "=" * 60)
    print("MLflow успешно настроен (версия 2.x+ style)!")
    print("=" * 60)
    print(f"\nЗапустите UI командой: mlflow ui --backend-store-uri {tracking_uri}")
    print("или используйте: just mlflow-ui\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Инициализация MLflow")
    parser.add_argument("--config", type=Path, default=Path("mlflow_config.yaml"))
    args = parser.parse_args()
    setup_mlflow(args.config)


if __name__ == "__main__":
    main()
