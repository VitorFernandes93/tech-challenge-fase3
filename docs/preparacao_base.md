# Preparação da base de modelagem

## 1. Objetivo

Definir a população elegível, a variável-alvo, as variáveis candidatas,
as exclusões por risco de data leakage e as regras de enriquecimento
territorial para a base individual da Fase 3.

A fonte principal é a tabela `silver.alunos`, construída na Fase 2.

## 2. População elegível

Serão considerados inicialmente os registros com:

- `avaliado = TRUE`

Os registros não avaliados serão excluídos da população de modelagem,
pois a ausência de classificação não significa que o aluno seja
necessariamente não alfabetizado.

Validação realizada:

| Ano | Alunos avaliados |
|---|---:|
| 2023 | 1.502.809 |
| 2024 | 1.851.852 |
| 2025 | 1.966.605 |
| **Total** | **5.321.266** |

Todos os alunos avaliados possuem `id_aluno` e target preenchidos.

## 3. Variável-alvo

A variável-alvo será `alfabetizado`:

- `TRUE`: alfabetizado.
- `FALSE`: não alfabetizado.

Distribuição da população elegível:

| Classe | Quantidade |
|---|---:|
| Alfabetizados | 3.287.584 |
| Não alfabetizados | 2.033.682 |
| **Total** | **5.321.266** |

Não foram encontrados targets nulos entre os alunos avaliados.

## 4. Variáveis candidatas

| Variável | Decisão inicial | Justificativa |
|---|---|---|
| `ano` | Manter | Contexto temporal da avaliação. |
| `rede_codigo` | Manter | Diferencia as redes de ensino. |
| `sigla_uf` | Manter | Contexto territorial. |
| `id_municipio` | Chave de enriquecimento | Permite associação com indicadores municipais. |
| `id_escola` | Excluir inicialmente | Identificador de alta cardinalidade. |

Os códigos observados em `rede_codigo` são:

- `2`: estadual.
- `3`: municipal.
- `4`: privada, presente em apenas 24 registros de 2024.
- `desconhecido`: 510 registros de 2025.

Os códigos originais serão preservados. Não haverá agrupamento silencioso.

## 5. Exclusões e riscos de data leakage

| Variável | Decisão | Motivo |
|---|---|---|
| `id_aluno` | Excluir | Identificador individual. |
| `serie` | Excluir | Todos os registros pertencem ao 2º ano. |
| `presente` | Excluir | Constante entre avaliados. |
| `caderno_preenchido` | Excluir | Constante entre avaliados. |
| `proficiencia` | Excluir | Informação produzida pela avaliação e associada ao target. |
| `alfabetizado` | Usar somente como target | É a variável que o modelo deverá prever. |

## 6. Dados territoriais ausentes

Em 2025, existem 510 alunos avaliados sem município, UF e rede conhecidos.

Esses registros serão preservados na população. Não serão atribuídas
localizações ou redes sem evidência.

## 7. Enriquecimento com IBGE

### Fonte adotada

Fonte oficial adotada: IBGE, SIDRA, Tabela 9542, ano 2022,
nível territorial municipal.

- Variável 950: Pessoas de 15 anos ou mais de idade.
- Categoria 1023: Pessoas alfabetizadas.
- Categoria 1024: Pessoas não alfabetizadas.
- Nível geográfico: município (5.570 municípios).

Consulta realizada pela API pública da SIDRA:
`https://apisidra.ibge.gov.br/values/t/9542/n6/all/v/950/p/2022`

As categorias de alfabetização são consultadas separadamente
por meio da classificação 59.

Indicador calculado:

taxa de alfabetização = alfabetizados / (alfabetizados + não alfabetizados) * 100

A taxa representa o contexto municipal da população de 15 anos
ou mais, não uma característica individual dos alunos avaliados.

### Preparação e validação

O script `src/data/preparar_ibge.py` consulta a API da SIDRA,
combina as duas categorias pelo código municipal e gera:

`data/interim/indicadores_alfabetizacao_ibge_2022.parquet`

Validações realizadas:

- 5.570 municípios.
- 5.570 códigos municipais únicos.
- Nenhum código municipal nulo ou duplicado.
- Nenhuma contagem nula, não numérica ou negativa.
- Denominador positivo em todos os municípios.
- Taxas entre 63,19% e 99,10%.
- Soma nacional de alfabetizados: 151.547.694.
- Soma nacional de não alfabetizados: 11.403.801.

Os totais nacionais foram conferidos com os valores oficiais
da SIDRA para 2022.

O indicador de 2022 será utilizado como variável contextual
territorial nas avaliações de 2023 a 2025. Sua defasagem temporal
deve ser considerada na interpretação dos resultados. A associação
não representa causalidade nem permite inferir características
individuais a partir de dados municipais.

### Cobertura da associação

O cruzamento foi realizado pela chave `id_municipio`, preservando
todos os registros da base de alunos por meio de uma associação
à esquerda (`left join`).

| Ano | Municípios com indicador | Alunos com indicador | Alunos sem indicador |
|---|---:|---:|---:|
| 2023 | 4.871 / 4.871 | 1.502.809 | 0 |
| 2024 | 5.517 / 5.517 | 1.851.852 | 0 |
| 2025 | 5.555 / 5.556 | 1.965.985 | 620 |
| **Total** | — | **5.320.646** | **620** |

A cobertura geral é de aproximadamente 99,988% dos registros.
Em 2023 e 2024, todos os alunos possuem correspondência municipal.
Em 2025, a cobertura é de aproximadamente 99,968%.

Os 620 registros sem indicador em 2025 estão divididos em dois grupos:

- **110 alunos de Boa Esperança do Norte (MT):** código municipal
  `5101837`. O município foi instalado em 2025 e não possui registro
  municipal próprio na referência SIDRA de 2022.
- **510 alunos sem município identificado:** também não possuem UF
  nem rede informadas na base original.

Todos esses registros serão preservados. O indicador territorial
permanecerá ausente nesses casos, sem substituição pela taxa de
municípios vizinhos ou imputação geográfica sem evidência.

### Investigação da divergência entre fontes

O CSV de agregados municipais do Censo 2022 foi comparado com a
SIDRA 9542 para os 5.570 municípios. Embora os códigos municipais
tenham correspondência completa, as contagens apresentaram diferenças:

- CSV: 151.103.860 alfabetizados e 11.289.301 não alfabetizados.
- SIDRA: 151.547.694 alfabetizados e 11.403.801 não alfabetizados.
- Diferença no total de pessoas: 558.334 a menos no CSV.
- 3.506 municípios apresentaram diferenças nas contagens de alfabetizados.
- Correlação entre as taxas municipais: 0,999864.
- Diferença média entre as taxas: 0,0333 ponto percentual.
- Diferença máxima absoluta: 2,7597 pontos percentuais.

A causa metodológica das diferenças não foi estabelecida. A alta
correlação entre as taxas não comprova equivalência dos universos
estatísticos.

Decisão: adotar exclusivamente a SIDRA 9542 para o indicador
territorial desta etapa. O CSV permanece como referência da
investigação, sem misturar contagens entre as fontes.

## 8. Princípios de preparação

- Preservar a população elegível e o target original.
- Não transformar ausência de avaliação em classe negativa.
- Não imputar geografia sem evidência.
- Preservar os códigos originais das categorias.
- Manter rastreabilidade das fontes externas.
- Evitar variáveis que revelem direta ou indiretamente o resultado
  da avaliação.
- Avaliar a disponibilidade temporal dos indicadores antes de
  qualquer validação ou uso preditivo.

## 9. Extração reproduzível da base individual

A extração foi implementada em:

`src/data/extrair_base_modelagem.py`

Características da extração:

- Fonte: `prismatic-fact-512912-r5.silver.alunos`.
- Filtro: `avaliado = TRUE`.
- Extração realizada em lotes de até 100.000 registros.
- Formato de saída: Parquet.
- Compressão: Snappy.
- Destino: `data/interim/base_alunos_avaliados.parquet`.

Colunas extraídas:

- `ano`
- `id_aluno`
- `id_municipio`
- `sigla_uf`
- `rede_codigo`
- `alfabetizado`

O campo `id_aluno` foi mantido para rastreabilidade e validação de
unicidade, mas não deverá ser utilizado como variável preditora.

### Resultado da extração

- Registros extraídos: 5.321.266.
- Bytes processados pelo BigQuery: 219.276.012.
- Tamanho do arquivo Parquet: 43.498.198 bytes.
- Job BigQuery: `ba6e13e3-30ed-402f-8f7e-4ea5efc76a65`.

### Validação do arquivo

A leitura foi realizada em lotes, utilizando PyArrow, sem carregar
toda a base simultaneamente na memória.

| Verificação | Resultado |
|---|---:|
| Total de registros | 5.321.266 |
| Registros de 2023 | 1.502.809 |
| Registros de 2024 | 1.851.852 |
| Registros de 2025 | 1.966.605 |
| Alfabetizados | 3.287.584 |
| Não alfabetizados | 2.033.682 |
| IDs de aluno nulos | 0 |
| Targets nulos | 0 |
| Municípios nulos | 510 |

A distribuição anual e a distribuição do target foram comparadas com
os resultados de referência obtidos no BigQuery.

A unicidade de `id_aluno` também foi verificada no BigQuery:

- 2023: zero duplicados.
- 2024: zero duplicados.
- 2025: zero duplicados.

Os 510 registros sem município pertencem a 2025 e foram preservados.

### Resultado e limitações

A extração foi concluída e o arquivo Parquet passou nas validações
de quantidade, esquema, distribuição, valores ausentes e integridade
dos registros.

Os arquivos de dados permanecem fora do controle de versão, protegidos
pelo `.gitignore`. O código de extração e a documentação serão
versionados para permitir a reprodução do processo.

A SIDRA 9542 foi adotada como fonte do indicador territorial. A
investigação da divergência com o CSV está registrada na seção 7.

### Escopo das próximas etapas

A base está preparada para iniciar a etapa de engenharia de atributos.

Permanecem fora do escopo desta etapa:

- Engenharia e seleção definitiva de atributos.
- Imputação e transformação de variáveis.
- Divisão entre treino e teste.
- Treinamento e avaliação de modelos.
- Construção de pipeline Scikit-learn.
