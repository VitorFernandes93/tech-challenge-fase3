"""Testes das métricas de avaliação."""

import pytest

from src.evaluation.metricas import avaliar_classificador


def test_calcula_metricas_de_classificacao_binaria():
    y_real = [0, 0, 1, 1]
    y_predito = [0, 1, 1, 1]
    scores = [0.1, 0.6, 0.7, 0.9]

    resultado = avaliar_classificador(y_real, y_predito, scores)

    assert resultado["accuracy"] == pytest.approx(0.75)
    assert resultado["balanced_accuracy"] == pytest.approx(0.75)
    assert resultado["precision"] == pytest.approx(2 / 3)
    assert resultado["recall"] == pytest.approx(1.0)
    assert resultado["f1"] == pytest.approx(0.8)

    assert resultado["precision_alfabetizado"] == pytest.approx(2 / 3)
    assert resultado["recall_alfabetizado"] == pytest.approx(1.0)
    assert resultado["recall_nao_alfabetizado"] == pytest.approx(0.5)
    assert resultado["f1_alfabetizado"] == pytest.approx(0.8)
    assert resultado["roc_auc"] == pytest.approx(1.0)
    assert resultado["average_precision"] == pytest.approx(1.0)

    assert resultado["tn"] == 1
    assert resultado["fp"] == 1
    assert resultado["fn"] == 0
    assert resultado["tp"] == 2


def test_metricas_nao_dividem_por_zero_quando_nao_ha_predicoes_positivas():
    y_real = [0, 0, 1, 1]
    y_predito = [0, 0, 0, 0]
    scores = [0.1, 0.2, 0.3, 0.4]

    resultado = avaliar_classificador(y_real, y_predito, scores)

    assert resultado["precision"] == 0.0
    assert resultado["recall"] == 0.0
    assert resultado["f1"] == 0.0
    assert resultado["tp"] == 0
    assert resultado["fn"] == 2
