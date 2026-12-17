## MODIFIED Requirements

### Requirement: Consultas por nível montadas da composição
O comando SHALL montar uma consulta por nível, com os DOIs das sementes diagnosticadas
unidos por `OR`. Os níveis SHALL ser cumulativos: (1) só os DOIs; (2) mais as cláusulas
de filtro da consulta; (3) mais a expressão de controle sem proximidade e sem exclusão; (4)
mais a expressão de controle sem exclusão; (X) mais a exclusão da base; (5) mais a executada.
Sem proximidade na base, o nível 3 se funde ao 4. Sem STR de exclusão, o nível X não existe, e
os níveis 3 e 4 são os mesmos de antes desta capacidade.

#### Scenario: Níveis da Scopus
- **WHEN** a Scopus declara `doi = "DOI({doi})"` e proximidade `W/5` entre as âncoras
- **THEN** o nível 1 é `(DOI(a) OR DOI(b) …)`; o 2 acrescenta as cláusulas de filtro de
  EB5; o 3 é o nível 1 com `AND` e o texto de EB5 sem proximidade; o 4, com o texto de EB5;
  o 5, com o texto de EB4

#### Scenario: Filtros na interface
- **WHEN** um critério da base tem destino de interface
- **THEN** o nível 2 relata o filtro a aplicar na interface, com o rótulo do critério, além
  do texto da consulta

#### Scenario: Base sem proximidade
- **WHEN** a composição da base não declara proximidade
- **THEN** o diagnóstico tem os níveis 1, 2, âncoras (3 e 4 fundidos) e 5

#### Scenario: Base sem modelo de DOI
- **WHEN** a fonte da base não declara `[composicao] doi`
- **THEN** o comando sai com REPROVADO, nomeando a base e o campo a declarar, sem gravar

#### Scenario: Base particionada
- **WHEN** a expressão de controle ou a executada da base tem mais de uma consulta
- **THEN** o comando sai com REPROVADO, nomeando a base e a expressão, sem gravar

#### Scenario: Níveis com exclusão
- **WHEN** a STRX existe e a Scopus declara negação `AND NOT`
- **THEN** os níveis 3 e 4 trazem o texto de EB5 sem o grupo de exclusão; o nível X, o texto de
  EB5 com ele; o 5, o texto de EB4 com ele; e `--retorno X N` informa o retorno do nível X

### Requirement: Causa atribuída pelo primeiro nível vazio
A causa de cada semente SHALL ser o primeiro nível em que o DOI dela não aparece. As
causas, em ordem, são: `não indexada`, `filtro`, `âncoras`, `proximidade`, `exclusão`,
`faceta não âncora`. Presente em todos os níveis, SHALL relatar `presente na executada`,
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

#### Scenario: Semente presente na executada
- **WHEN** o DOI de uma semente aparece no nível 5
- **THEN** a causa relatada é `presente na executada`, e o relato aponta a divergência com
  o casamento por título da recuperação das sementes

#### Scenario: Semente perdida pela exclusão
- **WHEN** o DOI de SE5 aparece no nível 4 e não no nível X
- **THEN** a causa de SE5 é `exclusão`, e o relato sugere rever os termos de `[excluidos]`, sem
  alterá-los
