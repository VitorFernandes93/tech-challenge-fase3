# Análise Exploratória Inicial — Tech Challenge Fase 3

## 1. Objetivo

Investigar a distribuição da variável-alvo `alfabetizado`, sua evolução por ano, diferenças entre redes de ensino e variações territoriais por Unidade da Federação (UF).

A análise utiliza a base individual de alunos avaliados extraída da camada `silver.alunos` da Fase 2.

## 2. Base analisada

- Arquivo: `data/interim/base_alunos_avaliados.parquet`
- Registros: 5.321.266
- Colunas: 6
- Anos: 2023, 2024 e 2025
- População: alunos com `avaliado = TRUE`

## 3. Distribuição da variável-alvo

| Classificação | Alunos | Percentual |
|---|---:|---:|
| Alfabetizados | 3.287.584 | 61,78% |
| Não alfabetizados | 2.033.682 | 38,22% |

Existe desequilíbrio moderado entre as classes. A classe minoritária, não alfabetizados, representa 38,22% da base.

Não foi tomada decisão de balanceamento nesta etapa. A avaliação de métricas e estratégias de modelagem ocorrerá posteriormente.

![Distribuição da variável-alvo](../reports/figures/01_distribuicao_target.png)

## 4. Evolução anual

| Ano | Total de avaliados | Alfabetizados | Não alfabetizados | Taxa de alfabetização |
|---|---:|---:|---:|---:|
| 2023 | 1.502.809 | 877.427 | 625.382 | 58,39% |
| 2024 | 1.851.852 | 1.107.119 | 744.733 | 59,78% |
| 2025 | 1.966.605 | 1.303.038 | 663.567 | 66,26% |

Variações observadas:

- 2023 para 2024: aumento de 1,39 ponto percentual.
- 2024 para 2025: aumento de 6,48 pontos percentuais.
- 2023 para 2025: aumento de 7,87 pontos percentuais.

A evolução é descritiva. Não permite concluir, isoladamente, que houve melhora causada por uma política ou intervenção específica.

![Evolução anual](../reports/figures/02_evolucao_anual.png)

## 5. Análise por rede de ensino

| Rede | Total de alunos | Alfabetizados | Taxa de alfabetização |
|---|---:|---:|---:|
| Estadual (2) | 615.794 | 388.705 | 63,12% |
| Municipal (3) | 4.704.938 | 2.898.510 | 61,61% |
| Privada (4) | 24 | 16 | 66,67% |
| Desconhecida | 510 | 353 | 69,22% |

A rede municipal representa aproximadamente 88,4% da base analisada e, por seu volume, tem grande influência na taxa geral.

A rede privada possui apenas 24 registros. Portanto, sua taxa não deve ser interpretada como evidência de desempenho representativo.

A categoria desconhecida foi preservada separadamente, sem imputação ou reclassificação arbitrária.

Entre 2023 e 2025, a taxa de alfabetização aumentou:

- Rede estadual: de 61,33% para 64,67% (+3,34 pontos percentuais).
- Rede municipal: de 58,10% para 66,48% (+8,38 pontos percentuais).

Em 2025, a taxa municipal ficou acima da estadual. Essa diferença é descritiva e pode refletir mudanças de composição, cobertura ou contexto. Não permite estabelecer causalidade.

![Taxa de alfabetização por rede e ano](../reports/figures/03_taxa_por_rede.png)

## 6. Análise territorial por Unidade da Federação

Considerando os três anos em conjunto e UFs com pelo menos 1.000 alunos avaliados, foram observadas as seguintes taxas:

**Maiores taxas:**

| UF | Taxa |
|---|---:|
| CE | 84,66% |
| PR | 74,88% |
| GO | 73,47% |
| ES | 72,69% |
| MG | 69,26% |

**Menores taxas:**

| UF | Taxa |
|---|---:|
| SE | 40,03% |
| RN | 42,56% |
| BA | 43,43% |
| AP | 49,70% |
| TO | 52,06% |

Esses resultados representam taxas agregadas dos três anos, e não exclusivamente o desempenho de 2025.

A cobertura territorial variou entre os anos:

- 2023: ausência de AC, DF, RR e SP na base de origem.
- 2024: ausência de RR.
- 2025: presença das 27 UFs, além de 510 registros avaliados com UF desconhecida.

A ausência de uma UF não deve ser interpretada como taxa zero. As comparações territoriais precisam considerar diferenças de cobertura e composição da população observada.

![Taxas de alfabetização por UF](../reports/figures/04_taxas_por_uf.png)

## 7. Limitações e decisões para as próximas etapas

1. A análise é descritiva e não permite inferir relações causais.
2. A cobertura territorial não é uniforme entre os anos.
3. A rede privada possui volume insuficiente para conclusões representativas.
4. Registros com rede ou UF desconhecida foram preservados como categorias separadas.
5. Não foi aplicada técnica de balanceamento das classes.
6. As taxas agregadas por UF e rede devem ser interpretadas considerando os respectivos volumes e a composição anual.
7. A análise não substitui a validação temporal e estatística que será realizada durante a modelagem.

As próximas etapas devem investigar variáveis contextuais e territoriais, realizar engenharia de atributos e preparar uma estratégia de validação temporal para os modelos supervisionados.
