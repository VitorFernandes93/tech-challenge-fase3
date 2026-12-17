# Tech Challenge FIAP — Fase 3

## Predição e Inteligência Analítica para Alfabetização no Brasil

**Autor:** Vitor Fernandes
**Instituição:** FIAP — Pós-graduação em Ciência de Dados
**Status:** Em desenvolvimento

## 1. Visão geral

Este projeto tem como objetivo desenvolver uma solução de Machine Learning para analisar fatores associados à alfabetização de estudantes do 2º ano do Ensino Fundamental e construir modelos supervisionados capazes de classificar o resultado de alfabetização.

A proposta é transformar dados educacionais e territoriais em informações analíticas que possam apoiar gestores públicos na compreensão de desigualdades, identificação de padrões e planejamento de políticas educacionais.

## 2. Objetivos

- Explorar e compreender os dados educacionais.
- Investigar fatores associados à alfabetização.
- Integrar informações educacionais e socioeconômicas.
- Desenvolver pipelines reproduzíveis de preparação de dados.
- Treinar e comparar modelos de classificação.
- Avaliar generalização temporal e possíveis vieses.
- Interpretar os resultados com Feature Importance e SHAP.
- Comunicar descobertas por meio de visualizações e recomendações analíticas.

## 3. Fonte de dados

A principal fonte educacional será a camada Gold construída na Fase 2 do Tech Challenge, armazenada no Google BigQuery.

Também serão investigadas fontes externas, com destaque para:

- IBGE — Censo Demográfico 2022.
- Indicadores territoriais e socioeconômicos municipais.
- Outras fontes públicas pertinentes, conforme disponibilidade e compatibilidade metodológica.

As bases não serão armazenadas diretamente neste repositório público.

## 4. Diagnóstico preliminar dos dados

A camada individual `silver.alunos` foi utilizada para o diagnóstico inicial.

- Registros totais: 6.090.791.
- Anos disponíveis: 2023, 2024 e 2025.
- População avaliada: 5.321.266 registros.
- Target: `alfabetizado`.
- Distribuição aproximada do target entre avaliados: 61,78% alfabetizados e 38,22% não alfabetizados.

Registros não avaliados serão tratados separadamente, pois a ausência de avaliação não representa necessariamente um resultado de não alfabetização.

A variável `proficiencia` não será utilizada como preditora no modelo principal, pois apresenta risco de vazamento de informação em relação ao target.

## 5. Estratégia experimental inicial

Será investigada uma validação temporal:

- Treinamento: 2023 e 2024.
- Teste: 2025.

Modelos candidatos:

- Regressão Logística.
- Random Forest.
- Gradient Boosting.

Métricas de avaliação:

- Precision.
- Recall.
- F1-score.
- ROC-AUC.
- Matriz de confusão.

A estratégia será refinada durante a análise exploratória e a preparação dos dados.

## 6. Estrutura do projeto

```text
tech-challenge-fase3/
├── data/
│   ├── raw/
│   ├── interim/
│   └── processed/
├── notebooks/
├── src/
│   ├── data/
│   ├── preprocessing/
│   ├── features/
│   ├── modeling/
│   ├── evaluation/
│   └── visualization/
├── tests/
├── reports/
│   └── figures/
├── docs/
├── images/
├── .gitignore
├── README.md
└── requirements.txt
```

## 7. Tecnologias previstas

- Python
- Google BigQuery
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- Seaborn
- SHAP
- Jupyter Notebook

## 8. Cuidados metodológicos

- Prevenir data leakage.
- Respeitar a dimensão temporal dos dados.
- Investigar valores ausentes e diferenças de cobertura territorial.
- Avaliar desempenho por grupos e regiões.
- Documentar limitações das fontes externas.
- Não publicar dados individuais ou informações sensíveis.

## 9. Status

Projeto em fase de estruturação e diagnóstico de dados.

As decisões finais de features, modelos e validação serão documentadas conforme os experimentos forem realizados.
