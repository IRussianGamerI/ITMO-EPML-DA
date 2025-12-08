"""Скрипт предобработки данных Heart Disease."""

import argparse
import json
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


def preprocess_data(input_path: Path, output_dir: Path, test_size: float = 0.2, random_state: int = 42) -> None:
    """Предобработка данных Heart Disease.

    Args:
        input_path: Путь к сырым данным
        output_dir: Директория для сохранения обработанных данных
        test_size: Размер тестовой выборки
        random_state: Seed для воспроизводимости
    """
    print(f"Загрузка данных из {input_path}...")
    df = pd.read_csv(input_path)

    print(f"Исходный размер: {df.shape}")
    print(f"Пропущенные значения:\n{df.isna().sum()}")

    # Обработка пропущенных значений - заполняем медианой для числовых колонок
    numeric_cols = df.select_dtypes(include=["float64", "int64"]).columns
    for col in numeric_cols:
        if df[col].isna().any() and col != "target":
            median_val = df[col].median()
            df[col].fillna(median_val, inplace=True)
            print(f"  Заполнили пропуски в {col} медианой: {median_val:.2f}")

    # Удаление строк с пропусками в целевой переменной (если есть)
    if df["target"].isna().any():
        df = df.dropna(subset=["target"])
        print(f"  Удалено строк с пропусками в target: {df['target'].isna().sum()}")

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
        "missing_values_filled": df.isna().sum().to_dict(),
        "target_distribution_train": y_train.value_counts().to_dict(),
        "target_distribution_test": y_test.value_counts().to_dict(),
    }

    stats_path = output_dir / "preprocessing_stats.json"
    with open(stats_path, "w") as f:
        json.dump(stats, f, indent=2)

    print(f"  Статистика: {stats_path}")


def main() -> None:
    """Основная функция."""
    parser = argparse.ArgumentParser(description="Предобработка датасета Heart Disease")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/raw/heart.csv"),
        help="Путь к сырым данным",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed"),
        help="Директория для обработанных данных",
    )
    parser.add_argument(
        "--test-size",
        type=float,
        default=0.2,
        help="Размер тестовой выборки (0-1)",
    )
    parser.add_argument(
        "--random-state",
        type=int,
        default=42,
        help="Random seed для воспроизводимости",
    )

    args = parser.parse_args()
    preprocess_data(args.input, args.output, args.test_size, args.random_state)


if __name__ == "__main__":
    main()
