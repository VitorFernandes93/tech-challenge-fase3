from pathlib import Path
import zipfile

import pandas as pd


RAIZ = Path(__file__).resolve().parents[2]
ARQUIVO_ZIP = RAIZ / "data/raw/Agregados_por_municipios_alfabetizacao_BR.zip"
ARQUIVO_SAIDA = RAIZ / "data/interim/indicadores_alfabetizacao_ibge_2022.parquet"

COLUNAS = ["CD_MUN", "NM_MUN", "V00900", "V00901"]


def preparar():
    if not ARQUIVO_ZIP.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {ARQUIVO_ZIP}")

    with zipfile.ZipFile(ARQUIVO_ZIP) as arquivo:
        csvs = [
            nome for nome in arquivo.namelist()
            if nome.lower().endswith(".csv")
        ]
        if len(csvs) != 1:
            raise ValueError(f"Esperado um CSV no ZIP; encontrados: {len(csvs)}")

        with arquivo.open(csvs[0]) as csv:
            df = pd.read_csv(
                csv,
                sep=";",
                usecols=COLUNAS,
                dtype={"CD_MUN": "string", "NM_MUN": "string"},
                encoding="utf-8-sig",
                encoding_errors="replace",
            )

    df = df.rename(columns={
        "CD_MUN": "id_municipio",
        "NM_MUN": "nome_municipio",
        "V00900": "populacao_alfabetizada_15_mais",
        "V00901": "populacao_nao_alfabetizada_15_mais",
    })

    colunas_numericas = [
        "populacao_alfabetizada_15_mais",
        "populacao_nao_alfabetizada_15_mais",
    ]

    for coluna in colunas_numericas:
        df[coluna] = pd.to_numeric(df[coluna], errors="coerce")

    denominador = (
        df["populacao_alfabetizada_15_mais"]
        + df["populacao_nao_alfabetizada_15_mais"]
    )

    df["taxa_alfabetizacao_15_mais"] = (
        df["populacao_alfabetizada_15_mais"] / denominador * 100
    ).where(denominador > 0)

    df["ano_referencia"] = 2022

    if df["id_municipio"].isna().any():
        raise ValueError("Existem códigos municipais nulos.")

    if df["id_municipio"].duplicated().any():
        raise ValueError("Existem códigos municipais duplicados.")

    if df[colunas_numericas].isna().any().any():
        raise ValueError("Existem contagens nulas ou não numéricas.")

    if (df[colunas_numericas] < 0).any().any():
        raise ValueError("Existem contagens negativas.")

    if denominador.le(0).any():
        raise ValueError("Existem municípios com denominador não positivo.")

    if not df["taxa_alfabetizacao_15_mais"].between(0, 100).all():
        raise ValueError("Existem taxas fora do intervalo de 0 a 100.")

    ARQUIVO_SAIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(ARQUIVO_SAIDA, index=False)

    print("Preparação concluída.")
    print(f"Arquivo: {ARQUIVO_SAIDA.relative_to(RAIZ)}")
    print(f"Municípios: {len(df):,}")
    print(f"Códigos únicos: {df['id_municipio'].nunique():,}")
    print(f"Códigos nulos: {df['id_municipio'].isna().sum()}")
    print(f"Taxa mínima: {df['taxa_alfabetizacao_15_mais'].min():.2f}%")
    print(f"Taxa mediana: {df['taxa_alfabetizacao_15_mais'].median():.2f}%")
    print(f"Taxa máxima: {df['taxa_alfabetizacao_15_mais'].max():.2f}%")
    print(f"Tamanho do Parquet: {ARQUIVO_SAIDA.stat().st_size:,} bytes")


if __name__ == "__main__":
    preparar()
