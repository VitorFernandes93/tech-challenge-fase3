"""Testes do módulo de pré-processamento."""

import numpy as np
import pandas as pd
import pytest

from src.preprocessing.pipeline import (
    preparar_variaveis,
    construir_preprocessador,
)


@pytest.fixture
def base_teste():
    return pd.DataFrame(
        {
            "ano": [2023, 2024, 2024, 2025],
            "id_aluno": ["A1", "A2", "A3", "A4"],
            "id_municipio": ["3550308", "3304557", "3106200", "5101837"],
            "sigla_uf": ["SP", "RJ", "MG", "MT"],
            "rede_codigo": ["3", "2", "3", "3"],
            "alfabetizado": [True, False, True, True],
            "taxa_alfabetizacao_15_mais": [95.0, 88.0, np.nan, np.nan],
        }
    )


def test_separa_preditores_e_target(base_teste):
    X, y = preparar_variaveis(base_teste)

    assert len(X) == len(base_teste)
    assert len(y) == len(base_teste)
    assert "alfabetizado" not in X.columns
    assert "id_aluno" not in X.columns
    assert "id_municipio" not in X.columns
    assert y.tolist() == [1, 0, 1, 1]


def test_cria_indicador_de_ausencia(base_teste):
    X, _ = preparar_variaveis(base_teste)

    assert X["taxa_territorial_ausente"].tolist() == [0, 0, 1, 1]


def test_rejeita_coluna_obrigatoria_ausente(base_teste):
    base = base_teste.drop(columns=["rede_codigo"])

    with pytest.raises(ValueError, match="Colunas obrigatórias ausentes"):
        preparar_variaveis(base)


def test_rejeita_target_nulo(base_teste):
    base = base_teste.copy()
    base["alfabetizado"] = base["alfabetizado"].astype("boolean")
    base.loc[0, "alfabetizado"] = pd.NA

    with pytest.raises(ValueError, match="target contém valores ausentes"):
        preparar_variaveis(base)


def test_pipeline_imputa_e_codifica(base_teste):
    X, _ = preparar_variaveis(base_teste)
    preprocessador = construir_preprocessador()

    transformado = preprocessador.fit_transform(X)

    assert transformado.shape[0] == len(base_teste)
    assert np.isfinite(transformado.data).all()


def test_pipeline_aceita_categoria_inedita(base_teste):
    treino = base_teste.iloc[:2].copy()
    teste = base_teste.iloc[2:].copy()

    X_treino, _ = preparar_variaveis(treino)
    X_teste, _ = preparar_variaveis(teste)

    preprocessador = construir_preprocessador()
    preprocessador.fit(X_treino)

    transformado = preprocessador.transform(X_teste)

    assert transformado.shape[0] == len(teste)
    assert transformado.shape[1] == len(
        preprocessador.get_feature_names_out()
    )
    assert np.isfinite(transformado.data).all()
