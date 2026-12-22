## ADDED Requirements

### Requirement: Exclusão em toda expressão do protocolo
Com a STR de exclusão presente, toda expressão do protocolo, geral ou complementar, SHALL
valer como a sua composição seguida de `AND NOT (STRX)`. A exclusão é implícita: a
`composicao` gravada MUST NOT citar a STRX, e a que a cita reprova com PROTOCOLO_ILEGIVEL,
nomeando a expressão. A leitura legível do protocolo e o relato SHALL mostrar a exclusão
junto de cada expressão.

#### Scenario: Exclusão na geral e nas complementares
- **WHEN** a STRX existe, a geral é `STR1 AND STR2` e uma complementar é `STR1 AND STR2 AND STR3`
- **THEN** a geral vale como `STR1 AND STR2 AND NOT (STRX)`, e a complementar como
  `STR1 AND STR2 AND STR3 AND NOT (STRX)`

#### Scenario: Composição cita a STRX
- **WHEN** a composição de uma expressão traz `AND NOT STRX`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a expressão e dizendo que a exclusão
  é aplicada pela geração

## REMOVED Requirements

### Requirement: Exclusão em toda expressão
**Reason**: O cenário fixava o número de expressões do protocolo.
**Migration**: "Exclusão em toda expressão do protocolo".
