from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from google.cloud import bigquery


PROJETO = "prismatic-fact-512912-r5"

DESTINO = (
    Path(__file__).resolve().parents[2]
    / "data/interim/base_alunos_avaliados.parquet"
)

ARQUIVO_TEMPORARIO = DESTINO.with_suffix(".tmp.parquet")

SQL = """
SELECT
    ano,
    id_aluno,
    id_municipio,
    sigla_uf,
    rede_codigo,
    alfabetizado
FROM `prismatic-fact-512912-r5.silver.alunos`
WHERE avaliado = TRUE
"""

TAMANHO_LOTE = 100_000

ESQUEMA = pa.schema([
    ("ano", pa.int64()),
    ("id_aluno", pa.string()),
    ("id_municipio", pa.string()),
    ("sigla_uf", pa.string()),
    ("rede_codigo", pa.string()),
    ("alfabetizado", pa.bool_()),
])


def extrair():
    client = bigquery.Client(project=PROJETO)

    DESTINO.parent.mkdir(parents=True, exist_ok=True)

    print("Iniciando consulta no BigQuery...")
    job = client.query(SQL)
    resultado = job.result(page_size=TAMANHO_LOTE)

    escritor = None
    total = 0

    try:
        escritor = pq.ParquetWriter(
            ARQUIVO_TEMPORARIO,
            ESQUEMA,
            compression="snappy",
        )

        for pagina in resultado.pages:
            linhas = [dict(linha.items()) for linha in pagina]

            if not linhas:
                continue

            tabela = pa.Table.from_pylist(
                linhas,
                schema=ESQUEMA,
            )

            escritor.write_table(tabela)
            total += tabela.num_rows

            print(f"Registros extraídos: {total:,}")

    finally:
        if escritor is not None:
            escritor.close()

    if total == 0:
        raise ValueError("A consulta não retornou registros.")

    arquivo_validacao = pq.ParquetFile(ARQUIVO_TEMPORARIO)

    if arquivo_validacao.metadata.num_rows != total:
        raise ValueError("A quantidade de registros no Parquet diverge da extração.")

    ARQUIVO_TEMPORARIO.replace(DESTINO)

    print("\n=== EXTRAÇÃO CONCLUÍDA ===")
    print(f"Job BigQuery: {job.job_id}")
    print(f"Bytes processados: {job.total_bytes_processed:,}")
    print(f"Arquivo: {DESTINO}")
    print(f"Total extraído: {total:,}")
    print(f"Tamanho: {DESTINO.stat().st_size:,} bytes")


if __name__ == "__main__":
    extrair()
