from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


BASE_DIR = Path(__file__).resolve().parents[2]
ARQUIVO_BASE = BASE_DIR / "data/interim/base_alunos_avaliados.parquet"
DIRETORIO_SAIDA = BASE_DIR / "reports/figures"

DIRETORIO_SAIDA.mkdir(parents=True, exist_ok=True)


def carregar_dados():
    df = pd.read_parquet(ARQUIVO_BASE)

    df["ano"] = df["ano"].astype(int)
    df["alfabetizado"] = df["alfabetizado"].astype(bool)

    return df


def grafico_distribuicao_target(df):
    contagem = df["alfabetizado"].value_counts().reindex(
        [False, True]
    )

    rotulos = ["Não alfabetizado", "Alfabetizado"]

    fig, ax = plt.subplots(figsize=(8, 5))

    barras = ax.bar(rotulos, contagem.values)

    ax.set_title("Distribuição dos alunos por alfabetização")
    ax.set_ylabel("Quantidade de alunos")
    ax.set_xlabel("Classificação")

    for barra, valor in zip(barras, contagem.values):
        percentual = valor / len(df) * 100
        ax.text(
            barra.get_x() + barra.get_width() / 2,
            barra.get_height(),
            f"{valor:,.0f}\n({percentual:.2f}%)",
            ha="center",
            va="bottom"
        )

    fig.tight_layout()
    fig.savefig(
        DIRETORIO_SAIDA / "01_distribuicao_target.png",
        dpi=150
    )
    plt.close(fig)


def grafico_evolucao_anual(df):
    resumo = (
        df.groupby("ano")["alfabetizado"]
        .mean()
        .mul(100)
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(
        resumo["ano"],
        resumo["alfabetizado"],
        marker="o"
    )

    ax.set_title("Evolução da taxa de alfabetização")
    ax.set_xlabel("Ano")
    ax.set_ylabel("Alunos alfabetizados (%)")
    ax.set_xticks(resumo["ano"])
    ax.set_ylim(0, 100)
    ax.grid(True, alpha=0.3)

    for _, linha in resumo.iterrows():
        ax.annotate(
            f"{linha['alfabetizado']:.2f}%",
            (linha["ano"], linha["alfabetizado"]),
            xytext=(0, 10),
            textcoords="offset points",
            ha="center"
        )

    fig.tight_layout()
    fig.savefig(
        DIRETORIO_SAIDA / "02_evolucao_anual.png",
        dpi=150
    )
    plt.close(fig)


def grafico_rede_por_ano(df):
    resumo = (
        df[df["rede_codigo"].isin(["2", "3"])]
        .groupby(["ano", "rede_codigo"])["alfabetizado"]
        .mean()
        .mul(100)
        .unstack()
    )

    resumo = resumo.rename(
        columns={
            "2": "Estadual",
            "3": "Municipal"
        }
    )

    fig, ax = plt.subplots(figsize=(9, 5))

    resumo.plot(kind="bar", ax=ax)

    ax.set_title("Taxa de alfabetização por rede de ensino")
    ax.set_xlabel("Ano")
    ax.set_ylabel("Alunos alfabetizados (%)")
    ax.set_ylim(0, 100)
    ax.legend(title="Rede")
    ax.grid(axis="y", alpha=0.3)
    ax.tick_params(axis="x", rotation=0)

    fig.tight_layout()
    fig.savefig(
        DIRETORIO_SAIDA / "03_taxa_por_rede.png",
        dpi=150
    )
    plt.close(fig)


def grafico_taxas_uf(df):
    resumo = (
        df[df["sigla_uf"] != "desconhecido"]
        .groupby("sigla_uf")
        .agg(
            total_alunos=("alfabetizado", "size"),
            taxa_alfabetizacao=("alfabetizado", "mean")
        )
    )

    resumo = resumo[resumo["total_alunos"] >= 1000]
    resumo["taxa_alfabetizacao"] *= 100

    maiores = resumo.nlargest(10, "taxa_alfabetizacao")
    menores = resumo.nsmallest(10, "taxa_alfabetizacao")

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    maiores.sort_values("taxa_alfabetizacao").plot(
        kind="barh",
        y="taxa_alfabetizacao",
        ax=axes[0],
        legend=False
    )

    menores.sort_values("taxa_alfabetizacao").plot(
        kind="barh",
        y="taxa_alfabetizacao",
        ax=axes[1],
        legend=False
    )

    axes[0].set_title("10 maiores taxas por UF")
    axes[1].set_title("10 menores taxas por UF")

    for ax in axes:
        ax.set_xlabel("Alunos alfabetizados (%)")
        ax.set_ylabel("UF")
        ax.set_xlim(0, 100)
        ax.grid(axis="x", alpha=0.3)

    fig.suptitle(
        "Taxa de alfabetização por UF (mínimo de 1.000 alunos)"
    )

    fig.tight_layout()
    fig.savefig(
        DIRETORIO_SAIDA / "04_taxas_por_uf.png",
        dpi=150
    )
    plt.close(fig)


def main():
    print("Carregando base...")
    df = carregar_dados()

    print(f"Registros analisados: {len(df):,}")

    print("Gerando gráficos...")
    grafico_distribuicao_target(df)
    grafico_evolucao_anual(df)
    grafico_rede_por_ano(df)
    grafico_taxas_uf(df)

    print("\nGráficos gerados com sucesso:")

    for arquivo in sorted(DIRETORIO_SAIDA.glob("*.png")):
        print(f"{arquivo.name}: {arquivo.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
