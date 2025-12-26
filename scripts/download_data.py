"""Скрипт для загрузки датасета Heart Disease.

Этот скрипт загружает датасет Heart Disease для классификации.
Можно скачать с Kaggle или использовать UCI ML Repository.
"""

import argparse
from pathlib import Path

import pandas as pd


def download_from_uci(output_path: Path) -> None:
    """Загрузка датасета Heart Disease из UCI ML Repository.

    Args:
        output_path: Путь для сохранения файла
    """
    # UCI Heart Disease Dataset (Cleveland)
    url = "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data"

    # Названия колонок согласно документации
    column_names = [
        "age",
        "sex",
        "cp",  # chest pain type
        "trestbps",  # resting blood pressure
        "chol",  # serum cholesterol
        "fbs",  # fasting blood sugar
        "restecg",  # resting electrocardiographic results
        "thalach",  # maximum heart rate achieved
        "exang",  # exercise induced angina
        "oldpeak",  # ST depression induced by exercise
        "slope",  # slope of the peak exercise ST segment
        "ca",  # number of major vessels colored by flourosopy
        "thal",  # thalassemia
        "target",  # diagnosis of heart disease (0-4)
    ]

    try:
        # Загрузка данных
        df = pd.read_csv(url, names=column_names, na_values="?")

        # Преобразование target в бинарную классификацию (0 = нет болезни, 1 = есть болезнь)
        df["target"] = (df["target"] > 0).astype(int)

        # Сохранение
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)

        print(f"✓ Датасет успешно загружен: {output_path}")
        print(f"  Размер: {df.shape[0]} строк, {df.shape[1]} колонок")
        print(f"  Пропущенные значения: {df.isna().sum().sum()}")
        print("  Распределение целевой переменной:")
        print(df["target"].value_counts())

    except Exception as e:
        print(f"✗ Ошибка при загрузке данных: {e}")
        print("\n💡 Альтернативный вариант:")
        print("   Скачайте датасет вручную с Kaggle:")
        print("   https://www.kaggle.com/datasets/johnsmith88/heart-disease-dataset/")
        print(f"   И поместите файл в: {output_path}")
        raise


def main() -> None:
    """Основная функция."""
    parser = argparse.ArgumentParser(description="Загрузка датасета Heart Disease")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/raw/heart.csv"),
        help="Путь для сохранения датасета",
    )

    args = parser.parse_args()
    download_from_uci(args.output)


if __name__ == "__main__":
    main()
