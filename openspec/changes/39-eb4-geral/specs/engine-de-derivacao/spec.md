## MODIFIED Requirements

### Requirement: Ordenação e composição genérica
O engine SHALL manter a ordem determinística dos termos da string genérica — a ordem dos
termos do quadro na STR, sem as formas de plural — e SHALL compor as expressões genéricas a
partir das strings genéricas das facetas. A composição genérica MUST NOT aplicar campo,
filtro ou sintaxe de base.

#### Scenario: Composição genérica
- **WHEN** o protocolo declara uma expressão com a composição `STR1 AND STR2 AND (STR3 OR STR4)`
- **THEN** o engine produz a composição genérica correspondente, com as strings genéricas no
  lugar das STRs e sem sintaxe de base

#### Scenario: Ordem determinística
- **WHEN** o engine roda duas vezes com a mesma entrada
- **THEN** a string genérica e a composição são idênticas
