"""Construção do pipeline integrado de pré-processamento e modelagem."""

from sklearn.pipeline import Pipeline

from src.preprocessing.pipeline import construir_preprocessador


def construir_pipeline_modelo(classificador) -> Pipeline:
    """
    Integra o pré-processamento ao classificador informado.

    O pré-processador é ajustado exclusivamente nos dados recebidos
    durante o fit, evitando vazamento de informações entre partições.
    """
    return Pipeline(
        steps=[
            ("preprocessamento", construir_preprocessador()),
            ("modelo", classificador),
        ]
    )
