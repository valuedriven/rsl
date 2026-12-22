## ADDED Requirements

### Requirement: Nível lido da execução registrada da geral
O nível cuja expressão tem execução válida registrada na base, com o texto registrado igual
ao texto vigente da expressão, SHALL ser lido da exportação registrada, filtrada pelos DOIs,
e não ser pedido ao pesquisador. A execução sem texto registrado, ou com texto diferente do
vigente, MUST NOT ser lida: o nível vai ao roteiro, com o motivo. O relato SHALL dizer, por
nível, se ele é submetido ou lido de execução registrada, com a execução.

#### Scenario: Geral registrada
- **WHEN** a Scopus tem a geral registrada com o texto vigente
- **THEN** o nível da geral é lido de BD2/EX1, e o pesquisador submete só os níveis
  anteriores

#### Scenario: Geral com texto anterior
- **WHEN** a WoS tem a geral registrada com o texto anterior à mudança da STR2
- **THEN** o nível da geral não é lido da execução: o roteiro o pede, dizendo que a
  execução foi registrada com texto diferente do vigente

#### Scenario: Geral sem texto registrado
- **WHEN** a Scopus tem a geral registrada sem o campo `texto`
- **THEN** o nível da geral não é lido de BD2/EX1: o roteiro o pede, dizendo que a
  igualdade ao texto vigente não se confere

## MODIFIED Requirements

### Requirement: Consultas por nível montadas da composição
O comando SHALL montar uma consulta por nível, com os DOIs das sementes diagnosticadas
unidos por `OR`. Os níveis SHALL ser cumulativos: (1) só os DOIs; (2) mais as cláusulas
de filtro da consulta; (3) mais a geral sem proximidade e sem exclusão; (4) mais a
geral sem exclusão; (X) mais a exclusão da base, que completa a geral.
Sem proximidade na base, o nível 3 se funde ao 4. Sem STR de exclusão, o nível X não existe, e
o nível 4 é a geral.

#### Scenario: Níveis da Scopus
- **WHEN** a Scopus declara `doi = "DOI({doi})"` e proximidade `W/5` entre as âncoras
- **THEN** o nível 1 é `(DOI(a) OR DOI(b) …)`; o 2 acrescenta as cláusulas de filtro da
  geral; o 3 é o nível 1 com `AND` e o texto da geral sem proximidade; o 4, com o texto da geral

#### Scenario: Filtros na interface
- **WHEN** um critério da base tem destino de interface
- **THEN** o nível 2 relata o filtro a aplicar na interface, com o rótulo do critério, além
  do texto da consulta

#### Scenario: Base sem proximidade
- **WHEN** a composição da base não declara proximidade
- **THEN** o diagnóstico tem os níveis 1, 2 e a geral (3 e 4 fundidos)

#### Scenario: Base sem modelo de DOI
- **WHEN** a fonte da base não declara `[composicao] doi`
- **THEN** o comando sai com REPROVADO, nomeando a base e o campo a declarar, sem gravar

#### Scenario: Base particionada
- **WHEN** a geral da base tem mais de uma consulta
- **THEN** o comando sai com REPROVADO, nomeando a base e a expressão, sem gravar

#### Scenario: Níveis com exclusão
- **WHEN** a STRX existe e a Scopus declara negação `AND NOT`
- **THEN** os níveis 3 e 4 trazem o texto da geral sem o grupo de exclusão; o nível X, o texto da
  geral com ele; e `--retorno X N` informa o retorno do nível X

## REMOVED Requirements

### Requirement: Nível lido da execução registrada
**Reason**: Os cenários supõem a expressão de controle e o nível 5.
**Migration**: "Nível lido da execução registrada da geral".
