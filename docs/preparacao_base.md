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

Fonte candidata: agregados municipais do Censo Demográfico 2022.

Variáveis utilizadas:

- `CD_MUN`: código municipal.
- `NM_MUN`: nome municipal.
- `V00900`: população alfabetizada de 15 anos ou mais.
- `V00901`: população não alfabetizada de 15 anos ou mais.

Indicador calculado:

taxa de alfabetização = V00900 / (V00900 + V00901) * 100

A taxa representa o contexto municipal da população de 15 anos ou mais,
não uma característica individual dos alunos avaliados.

O arquivo original está em `data/raw` e a tabela intermediária
preparada está em `data/interim/indicadores_alfabetizacao_ibge_2022.parquet`.

Validação da tabela:

- 5.570 municípios.
- 5.570 códigos únicos.
- Nenhum código nulo.
- Taxas entre 65,14% e 99,19%.

### Cobertura da associação

| Ano | Municípios encontrados | Alunos correspondentes |
|---|---:|---:|
| 2023 | 4.871 / 4.871 | 1.502.809 |
| 2024 | 5.517 / 5.517 | 1.851.852 |
| 2025 | 5.555 / 5.556 | 1.965.985 / 1.966.095 |

O código `5101837`, associado a Boa Esperança do Norte (MT), não
possui registro municipal próprio no Censo 2022, pois o município foi
instalado em 2025. Os 110 alunos correspondentes serão preservados,
com indicador IBGE ausente. Não será utilizada a taxa de municípios
vizinhos como substituição.

### Ressalva sobre a fonte

Foram identificadas divergências entre os agregados municipais do CSV
e a SIDRA, Tabela 9542. A causa não foi estabelecida nesta etapa.

Portanto, o CSV está preparado e validado estruturalmente, mas sua
adoção definitiva como fonte do indicador permanece condicionada à
documentação e avaliação dessa divergência. Não misturar valores das
duas fontes.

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

A fonte IBGE permanece candidata, com a ressalva sobre a divergência
entre o CSV municipal e a SIDRA registrada na seção 7.

### Escopo das próximas etapas

A base está preparada para iniciar a etapa de engenharia de atributos.

Permanecem fora do escopo desta etapa:

- Engenharia e seleção definitiva de atributos.
- Imputação e transformação de variáveis.
- Divisão entre treino e teste.
- Treinamento e avaliação de modelos.
- Construção de pipeline Scikit-learn.
