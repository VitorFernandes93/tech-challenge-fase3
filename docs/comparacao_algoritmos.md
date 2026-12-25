# Comparação de Algoritmos — Predição da Alfabetização

## 1. Objetivo

Ampliar os experimentos iniciados com os modelos baseline, comparando
algoritmos lineares e não lineares para identificar possíveis ganhos
na predição da situação de alfabetização dos estudantes.

Foram avaliados Regressão Logística balanceada, Random Forest
balanceada e HistGradientBoosting balanceado.

## 2. Estratégia experimental

Foi utilizada a base `base_modelagem_com_contexto_territorial.parquet`.

Para manter a comparação reproduzível e viável computacionalmente,
foram selecionadas amostras estratificadas pelo target:

- Treinamento: 100.000 registros de 2023.
- Validação: 100.000 registros de 2024.
- Amostragem: `random_state=42`.
- Teste temporal final: 2025, reservado e não utilizado.

A divisão temporal preserva a ordem cronológica e simula a aplicação
do modelo em um período posterior ao treinamento.

O target foi definido como:

- 0: não alfabetizado.
- 1: alfabetizado.

## 3. Variáveis preditoras

Foram utilizadas as mesmas variáveis dos experimentos baseline:

- `sigla_uf`;
- `rede_codigo`;
- `taxa_alfabetizacao_15_mais`;
- `taxa_territorial_ausente`.

O ano foi utilizado exclusivamente para a divisão temporal.
Identificadores individuais e territoriais não foram utilizados
como preditores.

O pré-processamento foi integrado aos modelos por meio de pipelines.
A saída esparsa foi mantida para os algoritmos compatíveis.
O HistGradientBoosting exigiu conversão da matriz para formato denso.

## 4. Algoritmos e configurações

### 4.1 Regressão Logística balanceada

- Solver: `lbfgs`.
- Máximo de iterações: 300.
- Ponderação: `class_weight="balanced"`.
- Utilizada como referência linear.

### 4.2 Random Forest balanceada

- Número de árvores: 200.
- Profundidade máxima: 12.
- Mínimo de amostras por folha: 20.
- Ponderação: `class_weight="balanced"`.
- Paralelismo: 4 jobs.
- Semente aleatória: 42.

### 4.3 HistGradientBoosting balanceado

- Número máximo de iterações: 100.
- Profundidade máxima: 8.
- Taxa de aprendizado: 0,1.
- Mínimo de amostras por folha: 50.
- Regularização L2: 1,0.
- Early stopping habilitado.
- Ponderação: `class_weight="balanced"`.
- Semente aleatória: 42.

As configurações são parâmetros experimentais iniciais, não
hiperparâmetros definitivamente otimizados.

## 5. Resultados na validação de 2024

| Modelo | Balanced Accuracy | Recall alfabetizado | Recall não alfabetizado | ROC AUC | Average Precision | Tempo (s) |
|---|---:|---:|---:|---:|---:|---:|
| Random Forest balanceada | 0,5820 | 0,4902 | 0,6739 | 0,6160 | 0,7027 | 9,30 |
| HistGradientBoosting balanceado | 0,5804 | 0,4901 | 0,6707 | 0,6215 | 0,7077 | 2,45 |
| Regressão Logística balanceada | 0,5736 | 0,4608 | 0,6863 | 0,6094 | 0,6964 | 0,60 |

O tempo apresentado representa o tempo total medido pelo experimento,
incluindo as etapas de pré-processamento necessárias, treinamento
e geração das previsões. Não representa apenas o tempo de ajuste
do classificador.

## 6. Interpretação dos resultados

### Random Forest

Apresentou a maior Balanced Accuracy (0,5820), indicando o melhor
equilíbrio entre o recall das duas classes nesta validação.

Também obteve ROC AUC de 0,6160 e Average Precision de 0,7027.
Seu tempo experimental foi de 9,30 segundos.

### HistGradientBoosting

Obteve a maior ROC AUC (0,6215) e Average Precision (0,7077).
Sua Balanced Accuracy (0,5804) ficou muito próxima da Random Forest,
com diferença de aproximadamente 0,0016.

O tempo total foi de 2,45 segundos, inferior ao da Random Forest.

### Regressão Logística balanceada

Apresentou Balanced Accuracy de 0,5736 e o maior recall de
não alfabetizados (0,6863) entre os três modelos.

Embora tenha desempenho inferior nas métricas gerais de equilíbrio,
permanece como referência linear e apresenta menor custo experimental.

## 7. Comparação com os baselines

A Regressão Logística balanceada havia alcançado Balanced Accuracy
de 0,5736 na comparação inicial.

Na comparação ampliada:

- Random Forest alcançou 0,5820.
- HistGradientBoosting alcançou 0,5804.
- Ambos apresentaram ganhos modestos em relação à referência linear.

A diferença entre os dois algoritmos de árvore é pequena.
Não há justificativa para declarar um vencedor definitivo apenas
com base nessa validação.

## 8. Decisões técnicas

1. Manter Random Forest e HistGradientBoosting como candidatos
   principais para as próximas etapas.
2. Preservar a Regressão Logística balanceada como referência linear.
3. Considerar Balanced Accuracy, ROC AUC, Average Precision e
   recall de não alfabetizados em conjunto.
4. Não escolher o modelo somente pela Accuracy.
5. Não utilizar 2025 para seleção ou ajuste de hiperparâmetros.
6. Não estabelecer limiar definitivo nesta etapa.

A Random Forest lidera em Balanced Accuracy, enquanto o
HistGradientBoosting apresenta melhores métricas de ordenação
e menor tempo experimental. A escolha deve considerar também
a finalidade da análise e a capacidade de identificar estudantes
não alfabetizados.

## 9. Limitações

- A comparação utiliza amostras de 100 mil registros por ano,
  e não toda a população disponível.
- A validação cobre somente 2024 como período posterior ao treino.
- Existem apenas três anos de observações na base.
- As variáveis preditoras disponíveis ainda são limitadas.
- A diferença de desempenho entre os modelos de árvore é pequena.
- Não foi realizada otimização sistemática de hiperparâmetros.
- Os resultados não demonstram causalidade.
- O indicador municipal é agregado e não representa diretamente
  a condição individual do estudante.

## 10. Próximos passos

- Investigar otimização de hiperparâmetros sem utilizar 2025.
- Avaliar estabilidade dos modelos e sensibilidade aos limiares.
- Analisar importância das variáveis e explicabilidade.
- Realizar avaliação temporal final em 2025 somente após a seleção
  do modelo e das configurações.
- Interpretar os resultados para apoio ao planejamento educacional,
  sem decisões automatizadas individuais.

## 11. Artefatos

- Código: `src/modeling/comparar_algoritmos.py`.
- Resultados: `reports/comparacao_algoritmos.csv`.
- Baselines: `docs/modelos_baseline.md`.
- Estratégia temporal: `docs/estrategia_modelagem.md`.
