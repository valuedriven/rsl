## MODIFIED Requirements

### Requirement: Motivo do sem dado
Critério `sem dado` SHALL trazer o motivo do indicador que o alimenta. Havendo execução direta
de complementar registrada e a medição não sendo possível, o motivo SHALL ser o
dessa impossibilidade, e MUST NOT ser que nenhuma execução direta foi registrada.

#### Scenario: Fidelidade sem exportação
- **WHEN** a WoS tem execuções diretas ativas de duas complementares e as exportações não estão no
  cache
- **THEN** o critério de fidelidade sai `sem dado` e o motivo nomeia as exportações ausentes

#### Scenario: Fidelidade sem execução direta
- **WHEN** nenhuma base tem execução direta de complementar
- **THEN** o critério de fidelidade sai `sem dado` e o motivo diz que não há execução direta
  registrada

### Requirement: Ação corretiva da métrica
A ação da métrica defasada SHALL nomear as execuções defasadas e mandar reexecutá-las,
importá-las e remedir. A da métrica vigente fora do limiar SHALL mandar diagnosticar a causa,
com o comando ou a skill.

#### Scenario: Recuperação defasada
- **WHEN** a recuperação das sementes reprova porque a geral da WoS e da Scopus tem texto
  diferente do vigente
- **THEN** a ação nomeia a geral da WoS e a da Scopus, cada uma com a base e o id da expressão, `buscas importar` e `indicadores medir`, e
  diz que a execução nas bases é do pesquisador

#### Scenario: Recuperação vigente abaixo do limiar
- **WHEN** a recuperação, medida sobre execuções vigentes, fica abaixo do limiar
- **THEN** a ação manda diagnosticar a perda com `indicadores diagnosticar`, e não reexecutar a
  busca
