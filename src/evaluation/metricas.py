"""Métricas padronizadas para avaliação de modelos de classificação."""

from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def avaliar_classificador(
    y_real,
    y_predito,
    scores_positivos,
) -> dict:
    """
    Calcula métricas para classificação binária.

    Classe 0: não alfabetizado.
    Classe 1: alfabetizado.
    """

    matriz = confusion_matrix(y_real, y_predito, labels=[0, 1])
    tn, fp, fn, tp = matriz.ravel()

    return {
        "accuracy": float(accuracy_score(y_real, y_predito)),
        "balanced_accuracy": float(
            balanced_accuracy_score(y_real, y_predito)
        ),
        "precision_alfabetizado": float(
            precision_score(y_real, y_predito, zero_division=0)
        ),
        "recall_alfabetizado": float(
            recall_score(y_real, y_predito, zero_division=0)
        ),
        "recall_nao_alfabetizado": float(
            recall_score(
                y_real,
                y_predito,
                pos_label=0,
                zero_division=0,
            )
        ),
        "f1_alfabetizado": float(
            f1_score(y_real, y_predito, zero_division=0)
        ),
        # Aliases para compatibilidade com scripts anteriores.
        "precision": float(
            precision_score(y_real, y_predito, zero_division=0)
        ),
        "recall": float(
            recall_score(y_real, y_predito, zero_division=0)
        ),
        "f1": float(
            f1_score(y_real, y_predito, zero_division=0)
        ),
        "roc_auc": float(roc_auc_score(y_real, scores_positivos)),
        "average_precision": float(
            average_precision_score(y_real, scores_positivos)
        ),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
    }
