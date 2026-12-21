from pathlib import Path

import pandas as pd
import requests


RAIZ = Path(__file__).resolve().parents[2]
ARQUIVO_SAIDA = RAIZ / "data/interim/indicadores_alfabetizacao_ibge_2022.parquet"

URL_BASE = "https://apisidra.ibge.gov.br/values/t/9542/n6/all/v/950/p/2022"

CATEGORIAS = {
    "1023": "populacao_alfabetizada_15_mais",
    "1024": "populacao_nao_alfabetizada_15_mais",
}

TOTAIS_NACIONAIS_ESPERADOS = {
    "populacao_alfabetizada_15_mais": 151_547_694,
    "populacao_nao_alfabetizada_15_mais": 11_403_801,
}

QUANTIDADE_MUNICIPIOS_ESPERADA = 5570


def consultar_categoria(codigo, coluna):
    url = f"{URL_BASE}/c59/{codigo}"

    resposta = requests.get(url, timeout=120)
    resposta.raise_for_status()

    dados = resposta.json()

    if len(dados) <= 1:
        raise ValueError(f"Resposta vazia da SIDRA para a categoria {codigo}.")

    df = pd.DataFrame(dados[1:])

    colunas_necessarias = {"D1C", "D1N", "V"}
    if not colunas_necessarias.issubset(df.columns):
        raise ValueError(
            f"Resposta da SIDRA não contém as colunas esperadas: {df.columns.tolist()}"
        )

    df = df[["D1C", "D1N", "V"]].rename(
        columns={
            "D1C": "id_municipio",
            "D1N": "nome_municipio_com_uf",
            "V": coluna,
        }
    )

    df["id_municipio"] = (
        df["id_municipio"].astype("string").str.zfill(7)
    )
    df[coluna] = pd.to_numeric(df[coluna], errors="coerce")

    return df


def preparar():
    categorias = [
        consultar_categoria(codigo, coluna)
        for codigo, coluna in CATEGORIAS.items()
    ]

    categorias[1] = categorias[1].drop(
        columns="nome_municipio_com_uf"
    )

    df = categorias[0].merge(
        categorias[1],
        on="id_municipio",
        how="outer",
        validate="one_to_one",
        indicator=True,
    )

    if not df["_merge"].eq("both").all():
        raise ValueError("As categorias da SIDRA não possuem a mesma cobertura municipal.")

    df = df.drop(columns="_merge")

    df["nome_municipio"] = (
        df["nome_municipio_com_uf"]
        .str.rsplit(" - ", n=1)
        .str[0]
    )

    df = df.drop(columns="nome_municipio_com_uf")

    colunas_numericas = list(CATEGORIAS.values())

    if len(df) != QUANTIDADE_MUNICIPIOS_ESPERADA:
        raise ValueError(
            f"Esperados {QUANTIDADE_MUNICIPIOS_ESPERADA} municípios; "
            f"encontrados {len(df)}."
        )

    if df["id_municipio"].isna().any():
        raise ValueError("Existem códigos municipais nulos.")

    if df["id_municipio"].duplicated().any():
        raise ValueError("Existem códigos municipais duplicados.")

    if df[colunas_numericas].isna().any().any():
        raise ValueError("Existem contagens nulas ou não numéricas.")

    if (df[colunas_numericas] < 0).any().any():
        raise ValueError("Existem contagens negativas.")

    for coluna, total_esperado in TOTAIS_NACIONAIS_ESPERADOS.items():
        total_observado = int(df[coluna].sum())

        if total_observado != total_esperado:
            raise ValueError(
                f"Total nacional divergente em {coluna}: "
                f"esperado {total_esperado:,}, observado {total_observado:,}."
            )

    denominador = (
        df["populacao_alfabetizada_15_mais"]
        + df["populacao_nao_alfabetizada_15_mais"]
    )

    if denominador.le(0).any():
        raise ValueError("Existem municípios com denominador não positivo.")

    df["taxa_alfabetizacao_15_mais"] = (
        df["populacao_alfabetizada_15_mais"] / denominador * 100
    )

    df["ano_referencia"] = 2022

    if not df["taxa_alfabetizacao_15_mais"].between(0, 100).all():
        raise ValueError("Existem taxas fora do intervalo de 0 a 100.")

    df = df.sort_values("id_municipio").reset_index(drop=True)

    ARQUIVO_SAIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(ARQUIVO_SAIDA, index=False)

    print("Preparação concluída.")
    print("Fonte: SIDRA/IBGE, Tabela 9542, variável 950, ano 2022.")
    print(f"Arquivo: {ARQUIVO_SAIDA.relative_to(RAIZ)}")
    print(f"Municípios: {len(df):,}")
    print(f"Códigos únicos: {df['id_municipio'].nunique():,}")
    print(f"Total alfabetizados: {df['populacao_alfabetizada_15_mais'].sum():,}")
    print(f"Total não alfabetizados: {df['populacao_nao_alfabetizada_15_mais'].sum():,}")
    print(f"Taxa mínima: {df['taxa_alfabetizacao_15_mais'].min():.2f}%")
    print(f"Taxa mediana: {df['taxa_alfabetizacao_15_mais'].median():.2f}%")
    print(f"Taxa máxima: {df['taxa_alfabetizacao_15_mais'].max():.2f}%")
    print(f"Tamanho do Parquet: {ARQUIVO_SAIDA.stat().st_size:,} bytes")


if __name__ == "__main__":
    preparar()
