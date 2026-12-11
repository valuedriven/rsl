## MODIFIED Requirements

### Requirement: Achados e backlog propostos
Cada problema relatado pelas verificações automáticas SHALL virar achado com identificador
local `A01`, componente, evidência, classe de conserto e dependentes impactados. As perguntas
de critério manual SHALL ser listadas numa lista própria, com `status: manual`, e não recebem
`A01` enquanto o revisor não as responder. O relatório MUST declarar que a prioridade é
proposta e que tratar o achado é decisão do pesquisador; nenhum subcomando SHALL gravar
arquivo a partir do backlog.

#### Scenario: Achado com evidência
- **WHEN** uma conferência reprova
- **THEN** o achado nomeia o comando e o componente que ele atinge

#### Scenario: Backlog não registrado
- **WHEN** o relatório lista `A01`
- **THEN** nenhum arquivo versionado é criado ou alterado

#### Scenario: Status epistêmico
- **WHEN** o relatório lista uma pergunta de critério manual
- **THEN** ela sai na lista de achados manuais, marcada como `manual`, e não como medida
