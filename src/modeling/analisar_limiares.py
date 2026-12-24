"""Analisa limiares de classificação na validação temporal."""

from pathlib import Path

import pandas as pd
from sklearn.linear_model import LogisticRegression

from src.evaluation.metricas import avaliar_classificador
from src.modeling.pipeline_modelo import construir_pipeline_modelo
from src.modeling.treinar_baselines import carregar_amostra_temporal
from src.preprocessing.pipeline import preparar_variaveis


LIMIARES = [0.30, 0.40, 0.50, 0.60, 0.70]
ARQUIVO_SAIDA = Path("reports/analise_limiares.csv")
RANDOM_STATE = 42


def main():
    print("Carregando amostra temporal...", flush=True)

    base = carregar_amostra_temporal()
    X, y = preparar_variaveis(base)

    treino = base["ano"].eq(2023)
    validacao = base["ano"].eq(2024)

    X_treino, y_treino = X.loc[treino], y.loc[treino]
    X_validacao, y_validacao = X.loc[validacao], y.loc[validacao]

    configuracoes = {
        "Regressão Logística": {},
        "Regressão Logística - classes balanceadas": {
            "class_weight": "balanced"
        },
    }

    resultados = []

    for nome, parametros in configuracoes.items():
        print(f"\nTreinando: {nome}", flush=True)

        classificador = LogisticRegression(
            solver="lbfgs",
            max_iter=300,
            random_state=RANDOM_STATE,
            **parametros,
        )

        modelo = construir_pipeline_modelo(classificador)
        modelo.fit(X_treino, y_treino)

        probabilidades = modelo.predict_proba(X_validacao)
        indice_positivo = list(modelo.classes_).index(1)
        scores = probabilidades[:, indice_positivo]

        for limiar in LIMIARES:
            predicoes = (scores >= limiar).astype("int8")

            metricas = avaliar_classificador(
                y_validacao,
                predicoes,
                scores,
            )

            resultados.append({
                "modelo": nome,
                "limiar": limiar,
                **metricas,
            })

    tabela = pd.DataFrame(resultados)
    ARQUIVO_SAIDA.parent.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(ARQUIVO_SAIDA, index=False)

    colunas = [
        "modelo",
        "limiar",
        "balanced_accuracy",
        "recall_alfabetizado",
        "recall_nao_alfabetizado",
        "precision_alfabetizado",
        "f1_alfabetizado",
    ]

    print("\n=== COMPARAÇÃO DE LIMIARES ===")
    print(tabela[colunas].round(4).to_string(index=False))
    print(f"\nResultados salvos em: {ARQUIVO_SAIDA}")


if __name__ == "__main__":
    main()
