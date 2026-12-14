## ADDED Requirements

### Requirement: Motivo do sem dado
Critério `sem dado` SHALL trazer o motivo do indicador que o alimenta. Havendo execução direta
de expressão de fidelidade registrada e a medição não sendo possível, o motivo SHALL ser o
dessa impossibilidade, e MUST NOT ser que nenhuma execução direta foi registrada.

#### Scenario: Fidelidade sem exportação
- **WHEN** a WoS tem execuções diretas ativas da EB2 e da EB3 e as exportações não estão no
  cache
- **THEN** o critério de fidelidade sai `sem dado` e o motivo nomeia as exportações ausentes

#### Scenario: Fidelidade sem execução direta
- **WHEN** nenhuma base tem execução direta de expressão de fidelidade
- **THEN** o critério de fidelidade sai `sem dado` e o motivo diz que não há execução direta
  registrada
