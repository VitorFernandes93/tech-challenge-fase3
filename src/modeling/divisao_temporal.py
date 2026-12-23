"""Divisão temporal dos dados para modelagem supervisionada."""

import pandas as pd

from src.preprocessing.pipeline import preparar_variaveis


ANO_TREINO = 2023
ANO_VALIDACAO = 2024
ANO_TESTE = 2025


def separar_dados_temporais(
    df: pd.DataFrame,
) -> tuple[
    pd.DataFrame,
    pd.Series,
    pd.DataFrame,
    pd.Series,
    pd.DataFrame,
    pd.Series,
]:
    """
    Separa treino, validação e teste respeitando a ordem temporal.

    2023: treinamento inicial.
    2024: validação e seleção de modelos.
    2025: teste temporal final.

    A variável ano é removida dos preditores.
    """

    if "ano" not in df.columns:
        raise ValueError("A coluna 'ano' é obrigatória para a divisão temporal.")

    if df["ano"].isna().any():
        raise ValueError("A coluna 'ano' contém valores ausentes.")

    anos_disponiveis = set(df["ano"].unique())
    anos_necessarios = {
        ANO_TREINO,
        ANO_VALIDACAO,
        ANO_TESTE,
    }

    if not anos_necessarios.issubset(anos_disponiveis):
        faltantes = sorted(anos_necessarios - anos_disponiveis)
        raise ValueError(f"Anos necessários ausentes: {faltantes}")

    X, y = preparar_variaveis(df)

    # Ano controla a separação, mas não será preditor.

    mascara_treino = df["ano"].eq(ANO_TREINO)
    mascara_validacao = df["ano"].eq(ANO_VALIDACAO)
    mascara_teste = df["ano"].eq(ANO_TESTE)

    X_treino = X.loc[mascara_treino].copy()
    y_treino = y.loc[mascara_treino].copy()

    X_validacao = X.loc[mascara_validacao].copy()
    y_validacao = y.loc[mascara_validacao].copy()

    X_teste = X.loc[mascara_teste].copy()
    y_teste = y.loc[mascara_teste].copy()

    return (
        X_treino,
        y_treino,
        X_validacao,
        y_validacao,
        X_teste,
        y_teste,
    )
