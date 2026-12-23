# Estratégia de Modelagem

## 1. Objetivo

Definir a estratégia de preparação, divisão temporal e avaliação dos
modelos supervisionados para classificação dos estudantes do 2º ano
do Ensino Fundamental quanto ao resultado de alfabetização.

O target utilizado é `alfabetizado`:

- `1`: alfabetizado;
- `0`: não alfabetizado.

A modelagem utiliza características educacionais e territoriais
disponíveis na base preparada para análise.

## 2. Estratégia de divisão temporal

A base contém registros dos anos de 2023, 2024 e 2025.

A divisão adotada respeita a ordem cronológica:

| Conjunto | Ano | Finalidade |
|---|---:|---|
| Treino | 2023 | Ajuste dos modelos |
| Validação | 2024 | Seleção e comparação de modelos |
| Teste final | 2025 | Avaliação final de generalização |

A função `separar_dados_temporais`, implementada em
`src/modeling/divisao_temporal.py`, realiza essa separação e verifica
a presença dos três anos, além de rejeitar anos ausentes ou nulos.

Após a seleção do modelo, a estratégia prevista é realizar o ajuste
final utilizando 2023 e 2024 em conjunto e avaliar uma única vez no
conjunto de teste de 2025. Essa etapa será implementada posteriormente.

## 3. Distribuição do target ao longo do tempo

A proporção de estudantes classificados como alfabetizados varia
entre os anos:

| Ano | Registros | Alfabetizados | Taxa |
|---|---:|---:|---:|
| 2023 | 1.502.809 | 877.427 | 58,39% |
| 2024 | 1.851.852 | 1.107.119 | 59,78% |
| 2025 | 1.966.605 | 1.303.038 | 66,26% |

A diferença entre os anos indica mudança na distribuição do target.
Esse comportamento deve ser considerado na interpretação dos
resultados, pois o desempenho em um ano não garante desempenho
equivalente em outro.

A validação temporal também permite observar os efeitos de mudanças
na composição dos registros e na distribuição das variáveis.

## 4. Definição das variáveis preditoras

As variáveis utilizadas no pipeline são:

| Variável | Tipo | Tratamento |
|---|---|---|
| `sigla_uf` | Categórica | Imputação e One-Hot Encoding |
| `rede_codigo` | Categórica | Imputação e One-Hot Encoding |
| `taxa_alfabetizacao_15_mais` | Numérica | Imputação pela mediana e padronização |
| `taxa_territorial_ausente` | Binária | Preservação dos valores 0 e 1 |

A coluna `ano` é utilizada exclusivamente para a divisão temporal,
não sendo fornecida aos modelos como preditora.

Essa decisão evita que o modelo dependa diretamente do ano de
referência e impede que 2025 seja tratado como uma categoria inédita
durante o treinamento.

As colunas identificadoras, como `id_aluno` e `id_municipio`, não
são utilizadas diretamente como preditoras.

## 5. Pipeline integrado

O módulo `src/modeling/pipeline_modelo.py` integra o
pré-processamento e o classificador em um único objeto
`sklearn.pipeline.Pipeline`.

A estrutura contém duas etapas:

1. `preprocessamento`: aplicação das transformações definidas em
   `src/preprocessing/pipeline.py`;
2. `modelo`: classificador supervisionado.

O ajuste do pipeline deve ocorrer exclusivamente com os dados de
treino de cada experimento.

As transformações aprendidas no treino são reutilizadas na validação
e no teste, evitando que informações dos conjuntos futuros influenciem
o ajuste do pré-processamento.

O One-Hot Encoder utiliza `handle_unknown="ignore"`, permitindo
processar categorias que não estavam presentes no conjunto de treino.

## 6. Atenção ao indicador de ausência territorial

A base apresenta 620 registros sem o indicador territorial
`taxa_alfabetizacao_15_mais`. Todos esses registros pertencem ao ano
de 2025.

Por consequência, a variável `taxa_territorial_ausente` será igual
a zero nos conjuntos de treino de 2023 e validação de 2024, não
apresentando variação nesses períodos.

O modelo não conseguirá aprender, durante o treinamento, um efeito
associado à ausência territorial que só aparece no teste de 2025.

Essa limitação deve ser considerada na avaliação. Será importante
monitorar o comportamento dessa variável e avaliar experimentos
de ablação, sem interpretar sua associação como causal.

## 7. Métricas de avaliação

A comparação dos modelos não deverá depender exclusivamente da
acurácia.

As métricas previstas são:

- **Balanced Accuracy:** média do recall das classes, útil diante
  de diferenças na frequência das classes.
- **Precision:** proporção de previsões positivas que estão corretas.
- **Recall:** proporção dos positivos reais identificados pelo modelo.
- **F1-score:** média harmônica entre precision e recall.
- **ROC AUC:** capacidade de discriminação entre as classes.
- **PR AUC:** avaliação da relação entre precision e recall.
- **Matriz de confusão:** análise dos tipos de erro cometidos.

As métricas serão analisadas em conjunto, considerando o objetivo
do projeto e os custos de diferentes tipos de erro.

## 8. Baselines

O primeiro experimento de integração utiliza um
`DummyClassifier` com estratégia `most_frequent`.

Esse classificador sempre prevê a classe mais frequente no conjunto
de treinamento e serve apenas como referência mínima.

A etapa seguinte deverá incluir baselines supervisionados, começando
pela Regressão Logística, para verificar se as variáveis disponíveis
conseguem produzir desempenho superior à referência simples.

## 9. Limitações e cuidados de interpretação

- A divisão temporal utiliza apenas três anos de dados.
- A distribuição do target varia entre os anos.
- A avaliação mede capacidade de generalização temporal, não
  estabelece relações causais.
- A cobertura territorial não é completa em todos os registros.
- A ausência do indicador territorial está concentrada em 2025.
- Resultados agregados não devem ser interpretados como explicações
  individuais do desempenho dos estudantes.

Essas limitações deverão acompanhar a interpretação dos resultados
e a apresentação final do projeto.

## 10. Implementação e testes

Os módulos implementados nesta etapa são:

- `src/modeling/divisao_temporal.py`
- `src/modeling/pipeline_modelo.py`

Os testes correspondentes verificam:

- separação correta dos anos;
- ausência da coluna `ano` entre os preditores;
- preservação dos registros e do target;
- rejeição de anos ausentes ou nulos;
- construção do pipeline integrado;
- aceitação de categorias inéditas na validação.

A avaliação dos modelos e a comparação de métricas serão
desenvolvidas nas próximas etapas.
