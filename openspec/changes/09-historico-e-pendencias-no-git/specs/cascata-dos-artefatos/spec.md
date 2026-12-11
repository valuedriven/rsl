## MODIFIED Requirements

### Requirement: Impacto declarado no registro de decisão
Toda emenda que altere componente do grafo SHALL declarar, na mensagem do commit que a
registra, os dependentes impactados lidos de `dependencias mostrar`, com as ações exigidas. O
registro MUST citar os componentes e as ações, sem transcrever contagem.

#### Scenario: Emenda com impacto
- **WHEN** uma emenda altera `QT3`
- **THEN** a mensagem do commit nomeia `STR3` e os procedimentos, e as ações de cada aresta

#### Scenario: Emenda de aresta manual
- **WHEN** a aresta impactada é `manual`
- **THEN** a mensagem do commit declara a revisão manual, e não uma verificação automática
