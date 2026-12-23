"""Testes do pipeline integrado de modelagem."""

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.pipeline import Pipeline

from src.modeling.pipeline_modelo import construir_pipeline_modelo


def test_constroi_pipeline_com_preprocessamento_e_modelo():
    modelo = construir_pipeline_modelo(
        DummyClassifier(strategy="most_frequent")
    )

    assert isinstance(modelo, Pipeline)
    assert list(modelo.named_steps.keys()) == [
        "preprocessamento",
        "modelo",
    ]


def test_pipeline_aceita_categorias_novas_na_validacao():
    X_treino = pd.DataFrame(
        {
            "sigla_uf": ["SP", "SP", "CE", "CE"],
            "rede_codigo": ["2", "3", "2", "3"],
            "taxa_alfabetizacao_15_mais": [
                90.0, 85.0, 95.0, 80.0
            ],
            "taxa_territorial_ausente": [0, 0, 0, 0],
        }
    )
    y_treino = pd.Series([1, 0, 1, 0])

    X_validacao = pd.DataFrame(
        {
            "sigla_uf": ["UF_NOVA"],
            "rede_codigo": ["REDE_NOVA"],
            "taxa_alfabetizacao_15_mais": [88.0],
            "taxa_territorial_ausente": [0],
        }
    )

    modelo = construir_pipeline_modelo(
        DummyClassifier(strategy="most_frequent")
    )

    # O ajuste ocorre exclusivamente com os dados de treino.
    modelo.fit(X_treino, y_treino)

    previsoes = modelo.predict(X_validacao)

    assert len(previsoes) == 1
    assert previsoes[0] in [0, 1]
    assert not pd.isna(previsoes).any()
