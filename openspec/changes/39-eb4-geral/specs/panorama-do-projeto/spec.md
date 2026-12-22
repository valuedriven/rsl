## MODIFIED Requirements

### Requirement: Identificados iguais aos de corpus contar
Os identificados, as duplicatas e os únicos por base que o panorama e a métrica de contagens
da busca exibem SHALL ser os de `corpus contar` para o mesmo registro: a soma de
`registros_lidos` das execuções ativas da geral, e não o retorno declarado de cada
execução.

#### Scenario: Exportação em lotes
- **WHEN** a geral da WoS tem cinco lotes ativos com retorno 4 798 cada e registros lidos
  que somam 4 798
- **THEN** o panorama mostra 4 798 identificados na WoS, o mesmo número de `corpus contar`

#### Scenario: Autoteste da contagem
- **WHEN** o autoteste registra uma execução em lotes e compara os identificados do panorama
  com os de `corpus contar`
- **THEN** o caso passa com os números iguais; com a soma do retorno de cada lote, o caso falha
