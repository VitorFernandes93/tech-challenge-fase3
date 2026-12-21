# Engenharia de atributos — contexto territorial

## 1. Objetivo

Enriquecer a base individual de alunos avaliados com um indicador
contextual de alfabetização municipal, para apoiar as etapas seguintes
de análise e modelagem preditiva.

O enriquecimento utiliza a taxa de alfabetização da população de
15 anos ou mais, calculada para cada município pelo IBGE, com dados
de 2022.

## 2. Fonte externa

- Fonte: IBGE — SIDRA.
- Tabela: 9542.
- Variável: 950.
- Ano de referência: 2022.
- Nível geográfico: município.
- Categoria 1023: pessoas alfabetizadas.
- Categoria 1024: pessoas não alfabetizadas.

A taxa municipal é calculada pela razão entre a população alfabetizada
e o total da população alfabetizada e não alfabetizada de 15 anos ou
mais, multiplicada por 100.

O indicador antecede temporalmente as avaliações de 2023, 2024 e 2025.
Essa defasagem deve ser considerada na interpretação dos resultados.

## 3. Atributo incorporado

| Atributo | Tipo | Descrição |
|---|---|---|
| `taxa_alfabetizacao_15_mais` | float64 | Percentual municipal de alfabetização da população de 15 anos ou mais, referência 2022 |

O atributo é contextual e territorial. Não representa a condição
individual de alfabetização do aluno.

As contagens populacionais utilizadas no cálculo permanecem na tabela
de referência do IBGE e não foram incorporadas automaticamente como
preditores.

## 4. Regra de associação

O enriquecimento é realizado pelo código municipal (`id_municipio`),
após padronização para texto com sete posições.

Foi utilizado `left join`, com validação `many_to_one`, garantindo
que todos os registros da base original fossem preservados e que cada
código municipal da referência correspondesse a no máximo um registro.

A base original não é sobrescrita.

## 5. Cobertura do indicador

| Ano | Total de alunos | Com indicador | Sem indicador | Cobertura |
|---|---:|---:|---:|---:|
| 2023 | 1.502.809 | 1.502.809 | 0 | 100,000% |
| 2024 | 1.851.852 | 1.851.852 | 0 | 100,000% |
| 2025 | 1.966.605 | 1.965.985 | 620 | 99,968% |
| **Total** | **5.321.266** | **5.320.646** | **620** | **99,988%** |

Os 620 registros sem indicador em 2025 são:

- 110 alunos de Boa Esperança do Norte (MT), código municipal
  `5101837`, município instalado em 2025 e sem registro próprio
  na referência territorial de 2022.
- 510 alunos sem município, UF ou rede identificados na base original.

Os registros foram preservados com o atributo territorial ausente.
Não houve imputação por municípios vizinhos ou atribuição geográfica
sem evidência.

## 6. Validações executadas

- Quantidade de registros preservada: 5.321.266.
- Duplicatas por `ano` e `id_aluno`: zero.
- Valores nulos no target `alfabetizado`: zero.
- Valores nulos no indicador territorial: 620.
- Taxas fora do intervalo de 0 a 100: zero.
- Ausências concentradas nos grupos previamente identificados.
- Associação validada como `many_to_one`.

## 7. Distribuição do indicador

Estatísticas calculadas sobre os 5.320.646 registros com indicador:

| Estatística | Taxa (%) |
|---|---:|
| Média | 92,177 |
| Desvio padrão | 6,700 |
| Mínimo | 63,186 |
| Primeiro quartil | 89,414 |
| Mediana | 95,101 |
| Terceiro quartil | 97,070 |
| Máximo | 99,096 |

Essas estatísticas descrevem a distribuição do atributo na base
individual enriquecida. Municípios com mais alunos avaliados têm
maior peso nessa distribuição.

## 8. Decisões para a modelagem

- `taxa_alfabetizacao_15_mais` será candidata a variável preditora.
- `id_aluno` é identificador e não deve ser usado como preditor.
- `id_municipio` será mantido para rastreabilidade e análises
  territoriais, mas não será tratado automaticamente como variável
  numérica.
- `ano` e `rede_codigo` poderão ser avaliados como atributos,
  respeitando a estratégia de validação temporal.
- `alfabetizado` permanece como variável-alvo.
- A ausência do indicador será tratada nas etapas de preparação
  do pipeline, sem imputação geográfica arbitrária.

A associação entre o indicador municipal e o resultado individual
não demonstra causalidade. Também não permite inferir a condição
individual de um aluno a partir da taxa de seu município.

## 9. Reprodutibilidade

Script de preparação da referência:

`src/data/preparar_ibge.py`

Script de enriquecimento:

`src/features/enriquecer_base.py`

Base individual original:

`data/interim/base_alunos_avaliados.parquet`

Referência territorial:

`data/interim/indicadores_alfabetizacao_ibge_2022.parquet`

Base enriquecida:

`data/processed/base_modelagem_com_contexto_territorial.parquet`
