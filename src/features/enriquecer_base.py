from pathlib import Path

import pandas as pd


BASE_ALUNOS = Path("data/interim/base_alunos_avaliados.parquet")
BASE_IBGE = Path("data/interim/indicadores_alfabetizacao_ibge_2022.parquet")
SAIDA = Path("data/processed/base_modelagem_com_contexto_territorial.parquet")


def normalizar_codigo_municipio(serie: pd.Series) -> pd.Series:
    """Padroniza códigos municipais sem preencher valores ausentes."""
    codigo = serie.astype("string").str.strip()
    codigo = codigo.mask(codigo.eq(""))
    return codigo.str.zfill(7)


def main() -> None:
    print("Carregando bases...")
    alunos = pd.read_parquet(BASE_ALUNOS)
    ibge = pd.read_parquet(BASE_IBGE)

    colunas_alunos = {
        "ano", "id_aluno", "id_municipio",
        "sigla_uf", "rede_codigo", "alfabetizado",
    }
    colunas_ibge = {
        "id_municipio", "taxa_alfabetizacao_15_mais",
    }

    if not colunas_alunos.issubset(alunos.columns):
        raise ValueError("A base de alunos não contém todas as colunas esperadas.")

    if not colunas_ibge.issubset(ibge.columns):
        raise ValueError("A base IBGE não contém todas as colunas esperadas.")

    if alunos.duplicated(["ano", "id_aluno"]).any():
        raise ValueError("Existem duplicatas por ano e id_aluno na base de alunos.")

    if ibge["id_municipio"].duplicated().any():
        raise ValueError("Existem códigos municipais duplicados na base IBGE.")

    if ibge["taxa_alfabetizacao_15_mais"].isna().any():
        raise ValueError("Existem taxas municipais ausentes na referência IBGE.")

    if not ibge["taxa_alfabetizacao_15_mais"].between(0, 100).all():
        raise ValueError("Existem taxas municipais fora do intervalo de 0 a 100.")

    quantidade_original = len(alunos)

    alunos["_chave_municipio"] = normalizar_codigo_municipio(
        alunos["id_municipio"]
    )
    ibge["_chave_municipio"] = normalizar_codigo_municipio(
        ibge["id_municipio"]
    )

    referencia = ibge[
        ["_chave_municipio", "taxa_alfabetizacao_15_mais"]
    ]

    resultado = alunos.merge(
        referencia,
        on="_chave_municipio",
        how="left",
        validate="many_to_one",
        indicator=True,
        sort=False,
    )

    correspondencias = int(resultado["_merge"].eq("both").sum())
    sem_correspondencia = int(resultado["_merge"].eq("left_only").sum())

    if len(resultado) != quantidade_original:
        raise ValueError("O cruzamento alterou a quantidade de alunos.")

    if resultado.duplicated(["ano", "id_aluno"]).any():
        raise ValueError("O cruzamento gerou duplicatas de alunos.")

    resultado = resultado.drop(
        columns=["_chave_municipio", "_merge"]
    )

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    resultado.to_parquet(SAIDA, index=False, compression="snappy")

    cobertura = correspondencias / quantidade_original * 100

    print("\nEnriquecimento concluído.")
    print(f"Registros originais: {quantidade_original:,}")
    print(f"Registros com indicador: {correspondencias:,}")
    print(f"Registros sem indicador: {sem_correspondencia:,}")
    print(f"Cobertura geral: {cobertura:.5f}%")
    print(f"Arquivo gerado: {SAIDA}")

    print("\nCobertura por ano:")
    resumo = (
        resultado.assign(
            indicador_presente=resultado["taxa_alfabetizacao_15_mais"].notna()
        )
        .groupby("ano")
        .agg(
            total_alunos=("id_aluno", "size"),
            alunos_com_indicador=("indicador_presente", "sum"),
        )
    )
    resumo["alunos_sem_indicador"] = (
        resumo["total_alunos"] - resumo["alunos_com_indicador"]
    )
    resumo["cobertura_pct"] = (
        resumo["alunos_com_indicador"] / resumo["total_alunos"] * 100
    )
    print(resumo.to_string())


if __name__ == "__main__":
    main()
