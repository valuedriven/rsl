## MODIFIED Requirements

### Requirement: Restrição por DOI declarada na fonte
A fonte de cada base SHALL poder declarar, em `[composicao]`, o campo opcional `doi`: o
modelo da restrição a um DOI, com o marcador `{doi}`. O código MUST NOT conter a forma da
restrição de nenhuma base. Modelo sem `{doi}` reprova a leitura da base com
PROTOCOLO_ILEGIVEL.

#### Scenario: Modelo declarado
- **WHEN** a fonte da Scopus declara `doi = "DOI({doi})"`
- **THEN** a restrição ao DOI `10.1111/exsy.12246` é `DOI(10.1111/exsy.12246)`

#### Scenario: Modelo sem marcador
- **WHEN** a fonte da WoS declara `doi = "DO="`
- **THEN** a leitura da WoS reprova com PROTOCOLO_ILEGIVEL, nomeando `composicao` e `doi`

#### Scenario: Campo na gramática
- **WHEN** se executa `projeto mostrar --gramatica`
- **THEN** `[composicao]` traz o campo `doi`, opcional, com a exigência do marcador

### Requirement: Sementes diagnosticadas
`indicadores diagnosticar --recuperacao --base <base>` SHALL diagnosticar as sementes que o arquivo de sementes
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
- **WHEN** se executa `indicadores diagnosticar --recuperacao --base scopus`
- **THEN** o terminal traz o texto dos níveis 1 a 3, a indicação de que os níveis 4 e 5 vêm
  de BD2/EX4 e BD2/EX1, e o exemplo da chamada com `--retorno`, `--exportacao` e
  `--data-hora`; nenhum arquivo é gravado
