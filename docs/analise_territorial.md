# Análise Territorial da Alfabetização

## 1. Objetivo

Aprofundar a análise exploratória da alfabetização por Unidade da Federação (UF), ano e rede de ensino, investigando diferenças territoriais, evolução temporal, volume de alunos avaliados e cobertura dos dados.

As análises são descritivas e não permitem estabelecer relações causais.

## 2. Base e metodologia

A análise utiliza `data/interim/base_alunos_avaliados.parquet`, com registros individuais de alunos avaliados nos anos de 2023, 2024 e 2025.

Foram utilizadas as seguintes variáveis:
- `ano`: ano da avaliação;
- `sigla_uf`: Unidade da Federação;
- `rede_codigo`: código da rede de ensino;
- `alfabetizado`: variável-alvo binária.

As taxas foram calculadas pela razão entre alunos alfabetizados e total de alunos avaliados em cada agrupamento.

Para comparações temporais, foram consideradas somente UFs com observações nos dois anos comparados. Ausência de observação não foi interpretada como taxa zero.

Na análise por rede:
- Código 2: rede estadual;
- Código 3: rede municipal.

Foi aplicado, adicionalmente, um filtro exploratório de pelo menos 1.000 alunos em cada ano da comparação. Esse filtro não altera nem exclui registros da base de modelagem.

## 3. Cobertura territorial

Após excluir os 510 registros com UF desconhecida em 2025:
- 2023: 23 UFs e 1.502.809 alunos;
- 2024: 26 UFs e 1.851.852 alunos;
- 2025: 27 UFs e 1.966.095 alunos.

A cobertura territorial varia entre os anos. Portanto, comparações devem considerar apenas UFs presentes nos períodos analisados.

Foram identificadas:
- 26 UFs comparáveis entre 2024 e 2025;
- 23 UFs comparáveis entre 2023 e 2025.

## 4. Evolução das taxas por UF

Entre 2024 e 2025, os maiores aumentos em pontos percentuais foram:
- BA: +19,82 p.p.;
- PI: +16,89 p.p.;
- AC: +16,56 p.p.;
- AL: +15,21 p.p.;
- PB: +14,58 p.p.

As menores variações foram:
- CE: -1,36 p.p.;
- SC: +0,22 p.p.;
- MG: +1,72 p.p.;
- SP: +2,35 p.p.;
- RJ: +4,76 p.p.

Na comparação entre 2023 e 2025, considerando 23 UFs:
- PI apresentou a maior variação positiva: +23,99 p.p.;
- RS apresentou a maior variação negativa: -11,01 p.p.;
- CE apresentou variação de -0,75 p.p.

As variações representam diferenças entre taxas observadas, não mudanças causadas por uma política ou intervenção específica.

## 5. Taxas e volumes de alunos

A variação das taxas foi analisada em conjunto com a variação do número de alunos avaliados entre 2024 e 2025.

Exemplos:
- BA: taxa de 35,96% para 55,78%; volume de alunos cresceu 15,50%.
- PI: taxa de 60,27% para 77,16%; volume cresceu 5,07%.
- AC: taxa de 51,90% para 68,46%; volume cresceu 2,17%.
- AL: taxa de 48,94% para 64,15%; volume cresceu 5,02%.
- PB: taxa de 56,61% para 71,19%; volume cresceu 10,21%.

O aumento da taxa não pode ser explicado automaticamente pela variação do volume. Mudanças na composição dos alunos avaliados, cobertura e outros fatores também podem influenciar os resultados.

## 6. Comparação entre redes de ensino

Na comparação inicial, com 25 UFs por rede:
- Estadual: variação média de +5,70 p.p. e mediana de +6,10 p.p.
- Municipal: variação média de +9,61 p.p. e mediana de +9,62 p.p.

Após aplicar o filtro de pelo menos 1.000 alunos em cada ano:
- Estadual: 15 comparações, média de +6,43 p.p. e mediana de +7,36 p.p.
- Municipal: 25 comparações, média de +9,61 p.p. e mediana de +9,62 p.p.

A rede municipal apresentou maior variação média e mediana nas duas análises.

A comparação filtrada possui quantidades diferentes de UFs por rede. Assim, os resultados não devem ser interpretados como uma comparação causal ou como estimativa nacional ponderada.

## 7. Cobertura por rede e limitação amostral

Entre as 25 UFs comparáveis em 2024 e 2025 para cada rede:
- Estadual: 15 grupos atingiram pelo menos 1.000 alunos em ambos os anos; 10 ficaram abaixo do limite.
- Municipal: os 25 grupos atingiram o limite.

Os grupos estaduais abaixo do limite foram:
BA, CE, GO, MA, MS, MT, PE, PI, PR e RJ.

Essa diferença de cobertura ajuda a explicar por que a análise filtrada possui 15 comparações estaduais e 25 municipais.

O limite de 1.000 alunos é um critério exploratório de volume, não uma garantia de representatividade estatística.

## 8. Principais achados

1. A evolução das taxas de alfabetização é heterogênea entre as UFs.
2. BA, PI, AC, AL e PB apresentaram aumentos expressivos entre 2024 e 2025.
3. A evolução municipal foi superior à estadual em média e mediana nas comparações realizadas.
4. O resultado estadual é mais sensível à exclusão de grupos com baixo volume de alunos.
5. Volume de alunos, cobertura e composição territorial precisam ser considerados na interpretação das taxas.

## 9. Implicações para a engenharia de atributos

As análises indicam que rede de ensino e contexto territorial merecem avaliação como possíveis atributos do modelo.

Candidatos a investigação:
- rede de ensino;
- UF;
- indicadores municipais de alfabetização e contexto socioeconômico;
- características territoriais disponíveis antes do momento da previsão.

A inclusão de indicadores agregados deverá respeitar a disponibilidade temporal da informação e evitar vazamento do alvo.

Taxas calculadas com resultados dos próprios alunos ou do mesmo período que se deseja prever não devem ser utilizadas como preditores.

## 10. Limitações

- As análises são descritivas e não identificam causalidade.
- A cobertura de UFs varia entre os anos.
- Existem registros com UF desconhecida.
- A composição dos alunos avaliados pode mudar entre períodos.
- A rede privada e outros grupos de baixo volume não foram objeto desta comparação.
- O filtro de 1.000 alunos não garante representatividade.
- Indicadores municipais do Censo 2022 ainda exigem validação da fonte e compatibilidade com outras referências consultadas.

## 11. Próximos passos

- Investigar e selecionar indicadores territoriais e socioeconômicos com fonte e período documentados.
- Definir regras de junção entre alunos e indicadores municipais.
- Avaliar cobertura e valores ausentes dos novos atributos.
- Preparar a engenharia de atributos sem utilizar informações posteriores ao momento da previsão.
