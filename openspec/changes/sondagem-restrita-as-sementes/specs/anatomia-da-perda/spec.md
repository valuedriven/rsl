## MODIFIED Requirements

### Requirement: Sementes diagnosticadas
`recuperacao diagnosticar <base>` SHALL diagnosticar as sementes que o arquivo de sementes
espera na base, que têm DOI e que a recuperação das sementes não conta como recuperadas na base (casamento
exato por título nos registros da executada). As esperadas sem DOI SHALL ser listadas como
não diagnosticáveis por DOI, com o identificador.

#### Scenario: Sementes perdidas na Scopus
- **WHEN** a executada da Scopus recuperou SE9 e não recuperou SE2, SE3, SE4, SE7 e SE8,
  todas com DOI
- **THEN** o diagnóstico cobre SE2, SE3, SE4, SE7 e SE8, e não SE9

#### Scenario: Semente sem DOI
- **WHEN** uma semente esperada na base não tem DOI no arquivo de sementes
- **THEN** ela aparece como não diagnosticável por DOI e não entra em nenhuma consulta

#### Scenario: Nada a diagnosticar
- **WHEN** a executada recuperou todas as sementes esperadas na base
- **THEN** o comando informa que não há perda a diagnosticar e sai com OK, sem gravar

### Requirement: Roteiro sem resultados
Sem `--retorno`, o comando SHALL imprimir o roteiro: as sementes diagnosticadas com o DOI,
o texto de cada nível a submeter, os níveis lidos de execução registrada e os argumentos
para registrar o resultado. Nesse modo, MUST NOT gravar.

#### Scenario: Roteiro da Scopus
- **WHEN** se executa `recuperacao diagnosticar scopus`
- **THEN** o terminal traz o texto dos níveis 1 a 3, a indicação de que os níveis 4 e 5 vêm
  de BD2/EX4 e BD2/EX1, e o exemplo da chamada com `--retorno`, `--exportacao` e
  `--data-hora`; nenhum arquivo é gravado

### Requirement: Causa atribuída pelo primeiro nível vazio
A causa de cada semente SHALL ser o primeiro nível em que o DOI dela não aparece. As
causas, em ordem, são: `não indexada`, `filtro`, `âncoras`, `proximidade`, `faceta não
âncora`. Presente em todos os níveis, SHALL relatar `presente na executada`, indício de
falha do casamento por título.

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
