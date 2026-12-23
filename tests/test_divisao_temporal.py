"""Testes da divisão temporal dos dados."""

import pandas as pd
import pytest

from src.modeling.divisao_temporal import separar_dados_temporais


@pytest.fixture
def base_teste():
    return pd.DataFrame(
        {
            "ano": [2023, 2023, 2024, 2024, 2025, 2025],
            "id_aluno": ["A1", "A2", "A3", "A4", "A5", "A6"],
            "id_municipio": [
                "3550308",
                "3550308",
                "3304557",
                "3304557",
                "3106200",
                "5101837",
            ],
            "sigla_uf": ["SP", "SP", "RJ", "RJ", "MG", "MT"],
            "rede_codigo": ["3", "2", "3", "2", "3", "3"],
            "alfabetizado": [True, False, True, False, True, False],
            "taxa_alfabetizacao_15_mais": [
                95.0, 95.0, 88.0, 88.0, 92.0, None
            ],
        }
    )


def test_separa_os_anos_corretamente(base_teste):
    X_treino, _, X_validacao, _, X_teste, _ = (
        separar_dados_temporais(base_teste)
    )

    assert len(X_treino) == 2
    assert len(X_validacao) == 2
    assert len(X_teste) == 2


def test_remove_ano_dos_preditores(base_teste):
    X_treino, _, X_validacao, _, X_teste, _ = (
        separar_dados_temporais(base_teste)
    )

    for X in [X_treino, X_validacao, X_teste]:
        assert "ano" not in X.columns


def test_preserva_registros_e_target(base_teste):
    X_treino, y_treino, X_validacao, y_validacao, X_teste, y_teste = (
        separar_dados_temporais(base_teste)
    )

    total = len(X_treino) + len(X_validacao) + len(X_teste)

    assert total == len(base_teste)
    assert len(y_treino) + len(y_validacao) + len(y_teste) == len(base_teste)
    assert y_treino.tolist() == [1, 0]
    assert y_validacao.tolist() == [1, 0]
    assert y_teste.tolist() == [1, 0]


def test_rejeita_ano_necessario_ausente(base_teste):
    base = base_teste[base_teste["ano"] != 2025].copy()

    with pytest.raises(ValueError, match="Anos necessários ausentes"):
        separar_dados_temporais(base)


def test_rejeita_coluna_ano_ausente(base_teste):
    base = base_teste.drop(columns=["ano"])

    with pytest.raises(ValueError, match="coluna 'ano' é obrigatória"):
        separar_dados_temporais(base)


def test_rejeita_ano_nulo(base_teste):
    base = base_teste.copy()
    base.loc[0, "ano"] = None

    with pytest.raises(ValueError, match="valores ausentes"):
        separar_dados_temporais(base)
