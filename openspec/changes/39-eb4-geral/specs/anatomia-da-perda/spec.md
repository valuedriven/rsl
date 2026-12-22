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

### Requirement: Causa atribuída pelo primeiro nível sem o DOI
A causa de cada semente SHALL ser o primeiro nível em que o DOI dela não aparece. As
causas, em ordem, são: `não indexada`, `filtro`, `âncoras`, `proximidade`, `exclusão`.
Presente em todos os níveis, inclusive no da geral, SHALL relatar `presente na geral`,
indício de falha do casamento por título.

#### Scenario: Semente não indexada
- **WHEN** o DOI de SE4 não aparece no nível 1
- **THEN** a causa de SE4 é `não indexada`, e o relato sugere `indexada = não` na planilha
  de recuperação das sementes, sem preenchê-la

#### Scenario: Semente filtrada
- **WHEN** o DOI de SE2 aparece no nível 1 e não no 2
- **THEN** a causa de SE2 é `filtro`, com o ano, o idioma e o tipo documental lidos da
  exportação do nível 1

#### Scenario: Semente perdida pela proximidade
- **WHEN** o DOI de SE7 aparece até o nível 3 e não no 4
- **THEN** a causa de SE7 é `proximidade`

#### Scenario: Semente presente na geral
- **WHEN** o DOI de uma semente aparece em todos os níveis, inclusive no da geral
- **THEN** a causa relatada é `presente na geral`, e o relato aponta a divergência com
  o casamento por título da recuperação das sementes

#### Scenario: Semente perdida pela exclusão
- **WHEN** o DOI de SE5 aparece no nível 4 e não no nível X
- **THEN** a causa de SE5 é `exclusão`, e o relato sugere rever os termos de `[excluidos]`, sem
  alterá-los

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

### Requirement: Sementes diagnosticadas
`indicadores diagnosticar --recuperacao --base <base>` SHALL diagnosticar as sementes que o arquivo de sementes
espera na base, que têm DOI e que a recuperação das sementes não conta como recuperadas na base (casamento
exato por título nos registros da geral). As esperadas sem DOI SHALL ser listadas como
não diagnosticáveis por DOI, com o identificador.

#### Scenario: Sementes perdidas na Scopus
- **WHEN** a geral da Scopus recuperou SE9 e não recuperou SE2, SE3, SE4, SE7 e SE8,
  todas com DOI
- **THEN** o diagnóstico cobre SE2, SE3, SE4, SE7 e SE8, e não SE9

#### Scenario: Semente sem DOI
- **WHEN** uma semente esperada na base não tem DOI no arquivo de sementes
- **THEN** ela aparece como não diagnosticável por DOI e não entra em nenhuma consulta

#### Scenario: Nada a diagnosticar
- **WHEN** a geral recuperou todas as sementes esperadas na base
- **THEN** o comando informa que não há perda a diagnosticar e sai com OK, sem gravar

### Requirement: Roteiro sem resultados
Sem `--retorno`, o comando SHALL imprimir o roteiro: as sementes diagnosticadas com o DOI,
o texto de cada nível a submeter, os níveis lidos de execução registrada e os argumentos
para registrar o resultado. Nesse modo, MUST NOT gravar.

#### Scenario: Roteiro da Scopus
- **WHEN** se executa `indicadores diagnosticar --recuperacao --base scopus`
- **THEN** o terminal traz o texto dos níveis a submeter, a indicação de que o nível da geral vem
  de BD2/EX1, e o exemplo da chamada com `--retorno`, `--exportacao` e
  `--data-hora`; nenhum arquivo é gravado

## REMOVED Requirements

### Requirement: Nível lido da execução registrada
**Reason**: Os cenários supõem a expressão de controle e o nível 5.
**Migration**: "Nível lido da execução registrada da geral".

### Requirement: Causa atribuída pelo primeiro nível vazio
**Reason**: A causa de a semente estar já na geral passa a se chamar `presente na geral`.
**Migration**: "Causa atribuída pelo primeiro nível sem o DOI".
