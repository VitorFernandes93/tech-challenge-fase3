# Modelos Baseline — Predição da Alfabetização

## 1. Objetivo

Estabelecer referências iniciais para a classificação da situação de
alfabetização dos estudantes, comparando um classificador trivial com
modelos de regressão logística.

O objetivo desta etapa é verificar se as variáveis disponíveis oferecem
capacidade preditiva superior a uma referência simples.

## 2. Base e estratégia experimental

A base utilizada foi `base_modelagem_com_contexto_territorial.parquet`,
com 5.321.266 registros e as variáveis individuais e territoriais
preparadas nas etapas anteriores.

Para reduzir o custo computacional dos experimentos, foi utilizada
uma amostra estratificada de 100.000 registros por ano:

- Treinamento: 100.000 registros de 2023.
- Validação: 100.000 registros de 2024.
- Teste temporal final: ano de 2025, reservado e não utilizado nesta etapa.

A amostragem utilizou `random_state=42` e estratificação pelo target.

O target foi definido como:

- 0: não alfabetizado.
- 1: alfabetizado.

## 3. Variáveis preditoras

Foram utilizadas:

- `sigla_uf`;
- `rede_codigo`;
- `taxa_alfabetizacao_15_mais`;
- `taxa_territorial_ausente`.

O ano foi utilizado exclusivamente para a divisão temporal.

Os identificadores individuais e territoriais não foram utilizados
como preditores.

A variável territorial representa um indicador agregado do município,
não uma característica individual do estudante.

## 4. Modelos avaliados

### 4.1 Dummy — classe majoritária

Classificador de referência com estratégia `most_frequent`.

Sua função é estabelecer o desempenho mínimo de uma regra que sempre
prevê a classe majoritária observada no treinamento.

### 4.2 Regressão Logística

Modelo linear de classificação, com solver `lbfgs`, máximo de
300 iterações e configuração padrão de ponderação das classes.

Foi utilizado como baseline interpretável.

### 4.3 Regressão Logística com classes balanceadas

Mesma configuração da regressão logística, mas com
`class_weight="balanced"`.

Essa configuração atribui pesos inversamente proporcionais à
frequência das classes no treinamento, buscando reduzir o efeito
do desbalanceamento.

## 5. Resultados na validação de 2024

| Modelo | Balanced Accuracy | Recall alfabetizado | Recall não alfabetizado | ROC AUC | Average Precision |
|---|---:|---:|---:|---:|---:|
| Dummy | 0,5000 | 1,0000 | 0,0000 | 0,5000 | 0,5978 |
| Regressão Logística | 0,5545 | 0,8724 | 0,2365 | 0,6094 | 0,6962 |
| Regressão Logística balanceada | 0,5736 | 0,4608 | 0,6863 | 0,6094 | 0,6964 |

A regressão logística superou o Dummy em Balanced Accuracy,
ROC AUC e Average Precision.

A ponderação das classes aumentou a Balanced Accuracy, mas reduziu
o recall da classe alfabetizado e aumentou o recall da classe
não alfabetizado.

A ROC AUC e a Average Precision permaneceram praticamente iguais
entre as duas regressões logísticas. Portanto, a ponderação alterou
principalmente o comportamento das classificações no limiar padrão,
sem produzir ganho expressivo na capacidade de ordenação dos casos.

## 6. Análise de limiares

Foram avaliados os limiares 0,30, 0,40, 0,50, 0,60 e 0,70,
sempre com treinamento em 2023 e validação em 2024.

A maior Balanced Accuracy observada foi 0,5736, obtida pela
regressão logística balanceada no limiar 0,50.

A regressão logística sem ponderação apresentou Balanced Accuracy
máxima de 0,5584 no limiar 0,60.

A alteração do limiar modifica o compromisso entre identificar
estudantes alfabetizados e não alfabetizados.

A escolha definitiva do limiar depende da finalidade de uso e
dos custos associados aos falsos positivos e falsos negativos.
Não foi estabelecido um limiar definitivo nesta etapa.

Os limiares foram comparados na validação e não devem ser
interpretados como evidência de desempenho no ano de 2025.

## 7. Métricas utilizadas

- Accuracy: proporção total de classificações corretas.
- Balanced Accuracy: média do recall das duas classes.
- Precision alfabetizado: proporção de previsões positivas corretas.
- Recall alfabetizado: proporção de alfabetizados identificados.
- Recall não alfabetizado: proporção de não alfabetizados identificados.
- F1 alfabetizado: média harmônica entre precision e recall da classe 1.
- ROC AUC: capacidade de ordenação entre as classes.
- Average Precision: resumo da curva precision-recall.
- Matriz de confusão: quantidades de verdadeiros e falsos positivos
  e negativos.

A classe positiva é alfabetizado (1). Por isso, a avaliação também
apresenta explicitamente o recall da classe 0.

## 8. Limitações

1. A amostra reduzida foi utilizada para viabilizar os experimentos.
2. A validação em 2024 representa uma avaliação temporal, mas não
   garante generalização para períodos futuros.
3. A base contém somente três anos de observações.
4. As variáveis preditoras são limitadas e agregadas em parte.
5. O indicador municipal não representa diretamente a realidade
   individual de cada estudante.
6. A associação encontrada não demonstra causalidade.
7. A variável de ausência territorial está associada ao ano de 2025,
   não oferecendo variação útil no treinamento de 2023.
8. O desempenho ainda é modesto e indica espaço para engenharia de
   atributos e avaliação de outros algoritmos.

## 9. Decisões e próximos passos

Foram mantidos três modelos para referência:

- Dummy como baseline mínimo;
- Regressão Logística como modelo linear de referência;
- Regressão Logística balanceada como alternativa para avaliar
  o equilíbrio entre as classes.

O ano de 2025 permanece reservado para a avaliação temporal final.

As próximas etapas devem investigar novos algoritmos, melhorar a
representação das variáveis, avaliar generalização e analisar
a importância das características.

Os resultados devem apoiar análises agregadas e planejamento
educacional, não decisões automatizadas individuais sobre estudantes.
