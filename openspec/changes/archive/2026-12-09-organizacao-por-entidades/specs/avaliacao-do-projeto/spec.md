## MODIFIED Requirements

### Requirement: Rubrica declarada em fonte única
A rubrica SHALL ser lida do arquivo de `[gestao] avaliacao`, fonte editada pelo pesquisador, com
versão, faixas, seções, critérios, tipo de verificação e pesos. Nenhum subcomando SHALL
gravar esse arquivo. Ausente, a avaliação termina com DADOS; fora da gramática, com
PROTOCOLO_ILEGIVEL.

#### Scenario: Rubrica lida
- **WHEN** o arquivo existe com seções e critérios
- **THEN** o dossiê lista cada seção declarada, na ordem da rubrica

#### Scenario: Arquivo ausente
- **WHEN** o arquivo de `[gestao] avaliacao` não existe
- **THEN** a avaliação termina com DADOS, nomeando o arquivo

#### Scenario: Fora da gramática
- **WHEN** uma seção não declara `peso`
- **THEN** a leitura termina com PROTOCOLO_ILEGIVEL, nomeando a seção e o campo

### Requirement: Achados e backlog propostos
Cada problema relatado pelas verificações automáticas SHALL virar achado com identificador
local `A01`, componente, evidência, classe de conserto e dependentes impactados. As perguntas
de critério manual SHALL ser listadas numa lista própria, com `status: manual`, e não recebem
`A01` enquanto o revisor não as responder. O relatório MUST declarar que a prioridade é
proposta e que a promoção a `PDnn` é decisão do pesquisador; nenhum subcomando SHALL gravar
o arquivo de `[gestao] pendencias`.

#### Scenario: Achado com evidência
- **WHEN** uma conferência reprova
- **THEN** o achado nomeia o comando e o componente que ele atinge

#### Scenario: Backlog não registrado
- **WHEN** o relatório lista `A01`
- **THEN** o arquivo de `[gestao] pendencias` permanece inalterado

#### Scenario: Status epistêmico
- **WHEN** o relatório lista uma pergunta de critério manual
- **THEN** ela sai na lista de achados manuais, marcada como `manual`, e não como medida
