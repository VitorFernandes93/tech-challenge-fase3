"""Treina e compara os modelos baseline com validação temporal."""

from pathlib import Path
from time import perf_counter

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

from src.evaluation.metricas import avaliar_classificador
from src.modeling.pipeline_modelo import construir_pipeline_modelo
from src.preprocessing.pipeline import preparar_variaveis


ARQUIVO_BASE = Path(
    "data/processed/base_modelagem_com_contexto_territorial.parquet"
)
ARQUIVO_RESULTADOS = Path("reports/baseline_modelos.csv")

TAMANHO_AMOSTRA = 100_000
RANDOM_STATE = 42


def carregar_amostra_temporal():
    """Seleciona amostras estratificadas de 2023 e 2024."""

    df = pd.read_parquet(ARQUIVO_BASE)
    amostras = []

    for ano in [2023, 2024]:
        dados_ano = df.loc[df["ano"].eq(ano)].copy()

        amostra, _ = train_test_split(
            dados_ano,
            train_size=TAMANHO_AMOSTRA,
            stratify=dados_ano["alfabetizado"],
            random_state=RANDOM_STATE,
        )

        amostras.append(amostra)

    return pd.concat(amostras, ignore_index=True)


def main():
    print("Carregando amostra temporal...", flush=True)

    base = carregar_amostra_temporal()
    X, y = preparar_variaveis(base)

    mascara_treino = base["ano"].eq(2023)
    mascara_validacao = base["ano"].eq(2024)

    X_treino = X.loc[mascara_treino]
    y_treino = y.loc[mascara_treino]

    X_validacao = X.loc[mascara_validacao]
    y_validacao = y.loc[mascara_validacao]

    print(f"Treino: {len(X_treino):,} registros")
    print(f"Validação: {len(X_validacao):,} registros")
    print(f"Features originais: {list(X.columns)}")

    modelos = {
        "Dummy - classe majoritária": DummyClassifier(
            strategy="most_frequent"
        ),
        "Regressão Logística": LogisticRegression(
            solver="lbfgs",
            max_iter=300,
            random_state=RANDOM_STATE,
        ),
        "Regressão Logística - classes balanceadas": LogisticRegression(
            solver="lbfgs",
            max_iter=300,
            class_weight="balanced",
            random_state=RANDOM_STATE,
        ),
    }

    resultados = []

    for nome, classificador in modelos.items():
        print(f"\nTreinando: {nome}", flush=True)

        modelo = construir_pipeline_modelo(classificador)

        inicio = perf_counter()
        modelo.fit(X_treino, y_treino)
        tempo_treino = perf_counter() - inicio

        predicoes = modelo.predict(X_validacao)
        probabilidades = modelo.predict_proba(X_validacao)

        indice_positivo = list(modelo.classes_).index(1)
        scores_positivos = probabilidades[:, indice_positivo]

        metricas = avaliar_classificador(
            y_validacao,
            predicoes,
            scores_positivos,
        )

        resultado = {
            "modelo": nome,
            "ano_treino": 2023,
            "ano_validacao": 2024,
            "n_treino": len(X_treino),
            "n_validacao": len(X_validacao),
            "tempo_treino_segundos": round(tempo_treino, 2),
            **metricas,
        }

        resultados.append(resultado)

        print(f"Tempo de treino: {tempo_treino:.2f} segundos")
        for metrica, valor in metricas.items():
            print(f"{metrica}: {valor}")

    tabela = pd.DataFrame(resultados)

    ARQUIVO_RESULTADOS.parent.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(ARQUIVO_RESULTADOS, index=False)

    print("\n=== COMPARAÇÃO FINAL ===")
    print(
        tabela[
            [
                "modelo",
                "balanced_accuracy",
                "precision",
                "recall",
                "f1",
                "roc_auc",
                "average_precision",
                "tempo_treino_segundos",
            ]
        ].to_string(index=False)
    )

    print(f"\nResultados salvos em: {ARQUIVO_RESULTADOS}")


if __name__ == "__main__":
    main()
