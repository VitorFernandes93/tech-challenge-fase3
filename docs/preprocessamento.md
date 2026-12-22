# Pré-processamento para modelagem

## 1. Objetivo

Preparar as variáveis da base enriquecida para os modelos supervisionados,
com tratamento reprodutível de valores ausentes, transformação de variáveis
numéricas e categóricas e prevenção de vazamento de informação (*data leakage*).

Base de entrada:

`data/processed/base_modelagem_com_contexto_territorial.parquet`

## 2. Seleção das variáveis

| Variável | Papel | Tratamento |
|---|---|---|
| `alfabetizado` | Target | Convertido para inteiro (0/1) |
| `ano` | Preditora | Categórica, One-Hot Encoding |
| `sigla_uf` | Preditora | Categórica, One-Hot Encoding |
| `rede_codigo` | Preditora | Categórica, One-Hot Encoding |
| `taxa_alfabetizacao_15_mais` | Preditora | Imputação pela mediana e padronização |
| `taxa_territorial_ausente` | Preditora | Indicador binário preservado em 0/1 |
| `id_aluno` | Identificador | Excluído dos preditores |
| `id_municipio` | Identificador territorial | Excluído dos preditores iniciais |

Os identificadores são preservados na base original para rastreabilidade
e possíveis agrupamentos em análises futuras.

## 3. Diagnóstico dos valores ausentes

Foram identificados 620 registros sem o indicador territorial
`taxa_alfabetizacao_15_mais`:

- 510 registros sem município e UF conhecidos;
- 110 registros associados ao município de Boa Esperança do Norte (MT),
  sem correspondência na referência territorial de 2022.

Todos os 620 casos pertencem ao ano de 2025.

A ausência não foi tratada como taxa zero. Também não foram utilizados
valores de municípios vizinhos nem o target para estimar o indicador.

## 4. Estratégia de tratamento

### Variável numérica

`taxa_alfabetizacao_15_mais`:

1. Imputação pela mediana, aprendida exclusivamente nos dados de treino.
2. Padronização com `StandardScaler`.

A imputação fica dentro do pipeline para evitar que estatísticas do conjunto
de teste influenciem o treinamento.

### Indicador binário

`taxa_territorial_ausente`:

- Criado antes da divisão entre treino e teste.
- Valor 0 para indicador disponível.
- Valor 1 para indicador ausente.
- Mantido sem padronização.

A criação explícita é importante porque, na validação temporal planejada,
o treino com 2023 e 2024 não contém ausências, enquanto 2025 contém os
620 casos. O `SimpleImputer(add_indicator=True)` não garantiria a criação
desse indicador quando o treino não apresenta valores ausentes.

### Variáveis categóricas

`ano`, `sigla_uf` e `rede_codigo`:

- Convertidas para texto.
- Imputação categórica com valor constante `desconhecido`.
- Codificação com `OneHotEncoder`.
- `handle_unknown="ignore"` permite categorias não observadas no treino
  sem interromper a transformação.

## 5. Prevenção de vazamento de informação

O target `alfabetizado` não integra os preditores.

Os identificadores `id_aluno` e `id_municipio` também não entram no
primeiro conjunto de preditores.

As estatísticas de imputação e padronização são aprendidas somente
durante o `fit` no conjunto de treino.

O pré-processador deve ser ajustado novamente dentro de cada divisão
de validação, sem utilizar informações do conjunto de teste.

## 6. Limitações e cuidados

- O indicador de ausência territorial está associado ao ano de 2025
  na base atual. Portanto, existe colinearidade com o período.
- Em uma validação temporal 2023/2024 para 2025, o modelo não aprenderá
  o efeito desse indicador a partir do treino, pois não há casos ausentes
  nesse período.
- O ano 2025 será uma categoria inédita nesse cenário temporal.
  `handle_unknown="ignore"` evita erro, mas não permite aprender
  um efeito específico para essa categoria.
- A categoria de rede privada possui apenas 24 registros e deve ser
  interpretada com cautela.
- A UF pode capturar padrões regionais e sua contribuição deverá ser
  avaliada na validação.
- A imputação é uma solução operacional para permitir o processamento;
  não elimina a limitação estrutural da ausência dos dados.

## 7. Implementação

Módulo:

`src/preprocessing/pipeline.py`

Funções:

- `preparar_variaveis(df)`: valida a base, separa preditores e target
  e cria o indicador de ausência.
- `construir_preprocessador()`: constrói o `ColumnTransformer` com
  pipelines numérico e categórico.

A transformação utiliza saída esparsa para reduzir o consumo de memória
decorrente da codificação One-Hot.

## 8. Testes e validações

Arquivo:

`tests/test_preprocessing.py`

Testes automatizados:

- Separação de preditores e target.
- Exclusão dos identificadores.
- Criação do indicador de ausência.
- Rejeição de coluna obrigatória ausente.
- Rejeição de target com valor ausente.
- Imputação e codificação.
- Aceitação de categoria inédita no conjunto de teste.

Validação adicional em amostra de 10.000 registros:

- 36 colunas transformadas.
- Indicador binário preservado em 0 e 1.
- Variável numérica com média 0 e desvio padrão 1.
- Valores finitos.
- Saída esparsa.
- Target preservado.

Essas verificações validam o pré-processamento, não a capacidade preditiva
ou a generalização de um modelo.
