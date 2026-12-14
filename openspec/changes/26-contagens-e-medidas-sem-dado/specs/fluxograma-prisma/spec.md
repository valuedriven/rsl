## MODIFIED Requirements

### Requirement: Contagens do fluxograma
`corpus contar` SHALL exibir os registros identificados por base (soma de `registros_lidos`
das execuções ativas da expressão que o protocolo declara executada), o total, as duplicatas
removidas (soma de `duplicatas_removidas` das mesmas execuções), os triados, os excluídos na
triagem, os avaliados em texto completo, os excluídos no texto completo e os incluídos. As
execuções das expressões de fidelidade e da expressão de controle MUST NOT entrar nos
identificados. Cada etapa conta os itens distintos do seu conjunto; cada exclusão, a diferença
para o conjunto da etapa seguinte.

#### Scenario: Saída em JSON
- **WHEN** se executa `corpus contar --json`
- **THEN** a saída traz as mesmas contagens e a origem de cada uma

#### Scenario: Triagem mapeada
- **WHEN** a triagem por título e resumo está mapeada a uma coleção com 120 itens e o texto
  completo a uma etiqueta com 30 itens, todos também na coleção da triagem
- **THEN** a saída traz 120 triados, 90 excluídos na triagem, 30 avaliados em texto completo,
  e os excluídos no texto completo e os incluídos como não mapeados

#### Scenario: Expressões fora do corpus
- **WHEN** a WoS tem execuções ativas da executada com 183 registros lidos, de duas
  expressões de fidelidade com 49 e 53 e da expressão de controle com 4 798
- **THEN** os identificados da WoS são 183

#### Scenario: Lotes de uma consulta
- **WHEN** a expressão executada da ERIC foi exportada em oito lotes ativos, cada um com o
  retorno 1 515 da consulta e registros lidos que somam 1 515
- **THEN** os identificados da ERIC são 1 515, e não oito vezes o retorno
