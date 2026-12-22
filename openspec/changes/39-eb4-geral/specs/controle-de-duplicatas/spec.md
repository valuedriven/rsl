## ADDED Requirements

### Requirement: Corpus da deduplicação é só a geral
O corpus da deduplicação SHALL ser o mesmo da derivação: só as execuções da versão ativa de
cada par base e expressão que o protocolo declara como geral, com status válido e estado não
excluído. As execuções vencidas e expurgadas MUST NOT ser lidas, movidas nem contadas, e o
relato SHALL nomeá-las como deixadas de fora.

#### Scenario: Complementar fora do corpus
- **WHEN** o mesmo estudo aparece na execução da geral e na de uma complementar
- **THEN** a complementar não é lida nem tocada no Zotero, o item da geral permanece, e os
  registros lidos da complementar não entram na contagem dos únicos

#### Scenario: Versão vencida fora do corpus
- **WHEN** um par tem uma execução vencida e uma ativa, e o mesmo estudo aparece nas duas
- **THEN** a execução vencida não é lida nem tocada, e o relato a nomeia como deixada de fora

#### Scenario: Versão expurgada fora do corpus
- **WHEN** um par tem uma execução expurgada e uma ativa
- **THEN** a execução expurgada não é lida nem tocada, e o relato a nomeia como deixada de fora

## MODIFIED Requirements

### Requirement: Primeira ocorrência permanece
A ordem do corpus SHALL ser a das bases na tabela do protocolo e, dentro de cada base, a das
execuções no registro. Em cada grupo de registros com a mesma chave, a primeira ocorrência
SHALL permanecer na coleção da execução e as demais SHALL ser movidas para a coleção de
duplicatas.

#### Scenario: WoS antes da Scopus
- **WHEN** o mesmo estudo aparece na WoS e na Scopus
- **THEN** o item da WoS permanece e o da Scopus é movido

#### Scenario: Duas execuções da mesma base
- **WHEN** o mesmo estudo aparece em duas execuções da geral na WoS
- **THEN** o da execução registrada primeiro permanece e o da outra é movido

## REMOVED Requirements

### Requirement: Corpus da deduplicação
**Reason**: O cenário do corpus nomeava o papel que deixou de existir.
**Migration**: "Corpus da deduplicação é só a geral".
