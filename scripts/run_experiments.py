"""Скрипт для запуска множественных ML экспериментов с MLflow tracking."""

import argparse
import logging
import sys
import warnings
from pathlib import Path

import pandas as pd
import yaml
from sklearn.ensemble import AdaBoostClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

# Добавляем путь к модулю epml_da
sys.path.insert(0, str(Path(__file__).parent.parent))
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

from epml_da.mlflow_utils import (
    MLflowExperiment,
    log_confusion_matrix_plot,
    log_feature_importance_plot,
    log_roc_curve_plot,
    setup_mlflow_tracking,
)

# Настройка логирования: подавляем только системный шум, не скрывая ошибки
logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

# Подавляем только специфические DeprecationWarnings от зависимостей, которые мы не контролируем
warnings.filterwarnings("ignore", category=DeprecationWarning, module="google.protobuf")
warnings.filterwarnings("ignore", category=FutureWarning, module="mlflow")

# Маппинг типов моделей на классы
MODEL_CLASSES = {
    "random_forest": RandomForestClassifier,
    "random_forest_deep": RandomForestClassifier,
    "random_forest_shallow": RandomForestClassifier,
    "logistic_regression": LogisticRegression,
    "logistic_regression_l1": LogisticRegression,
    "logistic_regression_strong": LogisticRegression,
    "svm_rbf": SVC,
    "svm_linear": SVC,
    "svm_poly": SVC,
    "xgboost": XGBClassifier,
    "xgboost_conservative": XGBClassifier,
    "xgboost_aggressive": XGBClassifier,
    "knn": KNeighborsClassifier,
    "knn_weighted": KNeighborsClassifier,
    "knn_large": KNeighborsClassifier,
    "decision_tree": DecisionTreeClassifier,
    "decision_tree_entropy": DecisionTreeClassifier,
    "naive_bayes": GaussianNB,
    "adaboost": AdaBoostClassifier,
    "adaboost_conservative": AdaBoostClassifier,
}


def run_single_experiment(model_type, model_params, train_df, test_df, experiment_name):
    """Запуск одного эксперимента."""
    print(f"\n{'=' * 70}")
    print(f"🔬 Запуск эксперимента: {model_type}")
    print(f"{'=' * 70}")

    X_train = train_df.drop("target", axis=1)
    y_train = train_df["target"]
    X_test = test_df.drop("target", axis=1)
    y_test = test_df["target"]

    # Использование context manager для run
    with MLflowExperiment(
        experiment_name=experiment_name, run_name=model_type, tags={"model_class": MODEL_CLASSES[model_type].__name__}
    ) as exp:
        # Логирование параметров модели вручную (для прозрачности)
        exp.log_params(model_params)

        print("📊 Обучение модели...")
        model_class = MODEL_CLASSES[model_type]

        if model_type.startswith("svm"):
            model = model_class(**model_params, probability=True)
        else:
            model = model_class(**model_params)

        model.fit(X_train, y_train)

        # Предсказания
        y_train_pred = model.predict(X_train)
        y_test_pred = model.predict(X_test)

        # Метрики
        metrics = {
            "train_accuracy": accuracy_score(y_train, y_train_pred),
            "train_precision": precision_score(y_train, y_train_pred),
            "train_recall": recall_score(y_train, y_train_pred),
            "train_f1": f1_score(y_train, y_train_pred),
            "test_accuracy": accuracy_score(y_test, y_test_pred),
            "test_precision": precision_score(y_test, y_test_pred),
            "test_recall": recall_score(y_test, y_test_pred),
            "test_f1": f1_score(y_test, y_test_pred),
        }

        exp.log_metrics(metrics)

        print("\n📈 Результаты на тестовой выборке:")
        print(f"  accuracy    : {metrics['test_accuracy']:.4f}")
        print(f"  f1_score    : {metrics['test_f1']:.4f}")

        # Логирование графиков
        log_confusion_matrix_plot(y_test, y_test_pred)

        if hasattr(model, "predict_proba"):
            y_test_proba = model.predict_proba(X_test)[:, 1]
            log_roc_curve_plot(y_test, y_test_proba)

        log_feature_importance_plot(model, X_train.columns.tolist())

        # Логирование модели (name вместо artifact_path для тишины)
        exp.log_model(model, "model")

        print(f"\n✅ Эксперимент '{model_type}' успешно завершен!")
        return metrics["test_accuracy"]


def run_all_experiments(params_path, train_path, test_path):
    """Запуск всех экспериментов из конфигурации."""
    print("🔬 Настройка MLflow tracking...")
    setup_mlflow_tracking()

    print("📖 Загрузка параметров из params.yaml...")
    with open(params_path) as f:
        all_params = yaml.safe_load(f)

    # Исправляем чтение параметров под структуру файла
    experiment_name = all_params.get("mlflow", {}).get("experiment_name", "Heart Disease Classification")
    model_params_dict = all_params.get("train", {}).get("model_params", {})

    # Создаем список конфигураций из словаря
    model_configs = [{"name": name, "params": params} for name, params in model_params_dict.items()]

    print("📥 Загрузка данных...")
    train_df = pd.read_csv(train_path)
    test_df = pd.read_csv(test_path)

    print(f"  Размер train: {train_df.shape}")
    print(f"  Размер test: {test_df.shape}")

    results = []

    if not model_configs:
        print("⚠ Эксперименты не найдены в params.yaml!")
        return

    print(f"\n{'=' * 70}")
    print(f"🚀 Запуск {len(model_configs)} экспериментов...")
    print(f"{'=' * 70}")

    for i, config in enumerate(model_configs, 1):
        model_type = config["name"]
        model_params = config["params"]

        print(f"\n[{i}/{len(model_configs)}] Эксперимент: {model_type}")
        try:
            acc = run_single_experiment(model_type, model_params, train_df, test_df, experiment_name)
            results.append({"name": model_type, "accuracy": acc})
        except Exception as e:
            print(f"❌ Ошибка в эксперименте {model_type}: {e}")

    if not results:
        print("❌ Ни один эксперимент не был завершен успешно.")
        return

    # Итоговая статистика
    results_df = pd.DataFrame(results).sort_values(by="accuracy", ascending=False)

    print(f"\n{'=' * 70}")
    print("📊 ИТОГОВАЯ СТАТИСТИКА")
    print(f"{'=' * 70}")
    print(f"Всего экспериментов: {len(model_configs)}")
    print(f"Успешных: {len(results)}")
    print("\n🏆 ТОП-5 МОДЕЛЕЙ ПО TEST ACCURACY:")
    print(results_df.head(5).to_string(index=False))
    print(f"{'=' * 70}")
    print("✅ Все эксперименты завершены!")
    print(f"{'=' * 70}")


def main():
    parser = argparse.ArgumentParser(description="Запуск ML экспериментов")
    parser.add_argument("--params", default="params.yaml", help="Путь к params.yaml")
    parser.add_argument("--train", default="data/processed/train.csv", help="Путь к train.csv")
    parser.add_argument("--test", default="data/processed/test.csv", help="Путь к test.csv")
    args = parser.parse_args()

    run_all_experiments(args.params, args.train, args.test)


if __name__ == "__main__":
    main()
