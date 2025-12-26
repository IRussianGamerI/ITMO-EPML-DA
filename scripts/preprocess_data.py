"""Скрипт предобработки данных Heart Disease с использованием Hydra и Pydantic."""

import json
import sys
from pathlib import Path

import hydra
import pandas as pd
from omegaconf import DictConfig, OmegaConf
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# Добавляем scripts/ в путь для импорта schemas
sys.path.insert(0, str(Path(__file__).parent))
from schemas import MainConfig


def preprocess_data(cfg: MainConfig) -> None:
    """Предобработка данных Heart Disease.

    Args:
        cfg: Валидированная конфигурация Pydantic
    """
    input_path = Path(cfg.data_raw)
    output_dir = Path(cfg.data_processed_dir)
    test_size = cfg.preprocess.test_size
    random_state = cfg.preprocess.random_state

    print(f"Загрузка данных из {input_path}...")
    if not input_path.exists():
        print(f"Ошибка: Файл {input_path} не найден.")
        return

    df = pd.read_csv(input_path)

    print(f"Исходный размер: {df.shape}")

    # Обработка пропущенных значений - заполняем медианой для числовых колонок
    numeric_cols = df.select_dtypes(include=["float64", "int64"]).columns
    for col in numeric_cols:
        if df[col].isna().any() and col != "target":
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
            print(f"  Заполнили пропуски в {col} медианой: {median_val:.2f}")

    # Удаление строк с пропусками в целевой переменной (если есть)
    if "target" in df.columns and df["target"].isna().any():
        df = df.dropna(subset=["target"])

    # Разделение на признаки и целевую переменную
    X = df.drop("target", axis=1)
    y = df["target"]

    # Разделение на train и test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    print(f"\nРазмер train: {X_train.shape[0]} образцов")
    print(f"Размер test: {X_test.shape[0]} образцов")

    # Масштабирование признаков
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Преобразование обратно в DataFrame для удобства
    X_train_scaled = pd.DataFrame(X_train_scaled, columns=X_train.columns)
    X_test_scaled = pd.DataFrame(X_test_scaled, columns=X_test.columns)

    # Сохранение обработанных данных
    output_dir.mkdir(parents=True, exist_ok=True)

    train_df = pd.concat([X_train_scaled, y_train.reset_index(drop=True)], axis=1)
    test_df = pd.concat([X_test_scaled, y_test.reset_index(drop=True)], axis=1)

    train_path = output_dir / "train.csv"
    test_path = output_dir / "test.csv"

    train_df.to_csv(train_path, index=False)
    test_df.to_csv(test_path, index=False)

    print("\n✓ Обработанные данные сохранены:")
    print(f"  Train: {train_path}")
    print(f"  Test: {test_path}")

    # Сохранение статистики предобработки
    stats = {
        "input_shape": df.shape,
        "train_shape": train_df.shape,
        "test_shape": test_df.shape,
        "test_size": test_size,
        "random_state": random_state,
        "target_distribution_train": y_train.value_counts().to_dict(),
        "target_distribution_test": y_test.value_counts().to_dict(),
    }

    stats_path = output_dir / "preprocessing_stats.json"
    with open(stats_path, "w") as f:
        json.dump(stats, f, indent=2)

    print(f"  Статистика: {stats_path}")


@hydra.main(version_base=None, config_path="../configs", config_name="main")
def main(cfg: DictConfig) -> None:
    """Основная функция с Hydra."""
    # Валидация через Pydantic
    try:
        raw_cfg = OmegaConf.to_container(cfg, resolve=True)
        validated_cfg = MainConfig(**raw_cfg)
        preprocess_data(validated_cfg)
    except Exception as e:
        print(f"Ошибка валидации конфигурации: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
