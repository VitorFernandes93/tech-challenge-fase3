"""Pré-processamento das variáveis para modelagem."""

import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


COLUNAS_OBRIGATORIAS = [
    "ano",
    "id_aluno",
    "sigla_uf",
    "rede_codigo",
    "alfabetizado",
    "taxa_alfabetizacao_15_mais",
]

COLUNAS_NUMERICAS = [
    "taxa_alfabetizacao_15_mais",
]

COLUNAS_BINARIAS = [
    "taxa_territorial_ausente",
]

COLUNAS_CATEGORICAS = [
    "ano",
    "sigla_uf",
    "rede_codigo",
]


def preparar_variaveis(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Separa preditores e target, excluindo identificadores."""

    ausentes = set(COLUNAS_OBRIGATORIAS) - set(df.columns)

    if ausentes:
        raise ValueError(
            f"Colunas obrigatórias ausentes: {sorted(ausentes)}"
        )

    if df["alfabetizado"].isna().any():
        raise ValueError("O target contém valores ausentes.")

    if not df["alfabetizado"].isin([True, False]).all():
        raise ValueError("O target deve conter apenas valores booleanos.")

    X = df[
        COLUNAS_CATEGORICAS + COLUNAS_NUMERICAS
    ].copy()

    y = df["alfabetizado"].astype("int8").copy()

    X["taxa_territorial_ausente"] = (
        X["taxa_alfabetizacao_15_mais"].isna().astype("int8")
    )

    for coluna in COLUNAS_CATEGORICAS:
        X[coluna] = X[coluna].astype(str)

    return X, y


def construir_preprocessador() -> ColumnTransformer:
    """Constrói o pré-processador numérico e categórico."""

    pipeline_numerico = Pipeline(
        steps=[
            ("imputacao", SimpleImputer(strategy="median")),
            ("padronizacao", StandardScaler()),
        ]
    )

    pipeline_categorico = Pipeline(
        steps=[
            (
                "imputacao",
                SimpleImputer(
                    strategy="constant",
                    fill_value="desconhecido",
                ),
            ),
            (
                "codificacao",
                OneHotEncoder(
                    handle_unknown="ignore",
                    sparse_output=True,
                ),
            ),
        ]
    )

    return ColumnTransformer(
        transformers=[
            (
                "numericas",
                pipeline_numerico,
                COLUNAS_NUMERICAS,
            ),
            (
                "binarias",
                "passthrough",
                COLUNAS_BINARIAS,
            ),
            (
                "categoricas",
                pipeline_categorico,
                COLUNAS_CATEGORICAS,
            ),
        ],
        remainder="drop",
    )
