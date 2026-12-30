# Spec Delta

## MODIFIED Requirements

### Requirement: Fidelidade por base e por complementar
`indicadores medir --fidelidade` SHALL receber a base e uma complementar, e SHALL derivar o
conjunto só das exportações da geral dessa base, com o vocabulário dela. O conjunto derivado SHALL
incluir todo registro dessas exportações que satisfaz a complementar, também o que está na geral de
outra base, e a medida MUST NOT depender das execuções registradas em outras bases nem da ordem em
que as bases são lidas. A execução direta SHALL
ser o arquivo dado ou, sem ele, as exportações registradas da complementar na base. Base sem a
geral registrada, ou sem execução direta registrada quando não se dá arquivo, MUST sair com
DADOS e nomear o registro que falta. A geral MUST ser recusada com USO.

#### Scenario: Corpus de outra base
- **WHEN** a WoS e a Scopus têm a geral registrada, e um registro só da geral da Scopus
  satisfaz uma complementar
- **THEN** a fidelidade dessa complementar na WoS não o conta no conjunto derivado

#### Scenario: Registro comum a duas bases
- **WHEN** o mesmo registro está na geral e na execução direta de uma complementar, na WoS e na
  Scopus, e a satisfaz pelo vocabulário das duas
- **THEN** a fidelidade dessa complementar o conta no conjunto derivado em cada uma das duas bases,
  e ele não entra na divergência de nenhuma

#### Scenario: Execução direta registrada
- **WHEN** uma complementar está registrada na WoS e se mede a sua fidelidade na WoS
- **THEN** a execução direta são as exportações registradas dessa complementar na WoS

#### Scenario: Sem execução direta
- **WHEN** a base não tem a complementar registrada e não se dá arquivo
- **THEN** o subcomando sai com DADOS e mostra o `buscas importar` que falta

#### Scenario: Geral recusada
- **WHEN** se pede a fidelidade da geral
- **THEN** o subcomando sai com USO, nomeando as complementares

### Requirement: Autoteste prova a fidelidade por base e a fronteira
O autoteste SHALL provar, com registros sintéticos e termos lidos do vocabulário das bases,
que a fidelidade de uma base não conta o registro da geral de outra base, que ela conta o registro
comum às duas, que sem
arquivo ela lê a execução direta registrada, e que um termo partido entre palavras-chave
ou entre título e resumo não é reconhecido.

#### Scenario: Mistura de bases reintroduzida
- **WHEN** o conjunto derivado volta a ler todas as bases
- **THEN** o caso de fidelidade por base falha

#### Scenario: Desconto entre bases reintroduzido
- **WHEN** o conjunto derivado volta a retirar o registro que outra base também trouxe
- **THEN** o caso do registro comum a duas bases falha

#### Scenario: Texto único reintroduzido
- **WHEN** o casamento volta a procurar os termos no texto unido
- **THEN** os casos de fronteira falham
