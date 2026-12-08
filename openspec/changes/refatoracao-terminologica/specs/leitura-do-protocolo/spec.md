## RENAMED Requirements

- FROM: `### Requirement: Tabela do controle terminológico identificada pelo título`
- TO: `### Requirement: Quadro terminológico identificado pelo título`

## MODIFIED Requirements

### Requirement: Cabeçalho da tabela de expressões conferido
O cabeçalho da tabela "Expressões de busca" SHALL coincidir exatamente, na ordem, com as
colunas declaradas na gramática: `ID`, `Expressão`, `Finalidade`, `Modo de execução` e
`Uso dos resultados`. Cabeçalho diferente MUST reprovar a leitura com PROTOCOLO_ILEGIVEL e
com mensagem que mostre o cabeçalho lido e o esperado. As colunas "Finalidade", "Modo de
execução" e "Uso dos resultados" são texto livre: o leitor não extrai delas referências,
notas nem faixa de sensibilidade.

#### Scenario: Coluna renomeada
- **WHEN** a coluna "Expressão" aparece como "Combinação de Strings"
- **THEN** a leitura reprova, mostrando o cabeçalho lido e o esperado

#### Scenario: Coluna de execução no nome antigo
- **WHEN** a tabela traz `ID | Expressão | Finalidade | Execução | Uso dos resultados`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, mostrando o cabeçalho esperado, com
  `Modo de execução`

#### Scenario: Cabeçalho anterior de três colunas
- **WHEN** a tabela traz `ID | Expressão de busca | Função protocolar`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, mostrando o cabeçalho esperado

#### Scenario: Cabeçalho antigo
- **WHEN** a tabela traz `ID expressão | Natureza | Expressão de busca | Detalhamento`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, mostrando o cabeçalho esperado

### Requirement: Quadro terminológico identificado pelo título
A seção dos quadros SHALL ter o título "Quadros terminológicos". Cada tabela dela SHALL ser
precedida de um título de nível 3 na forma `QTn (FCTn)`, com uma única faceta e com o número
do QT igual ao da faceta. Deve haver um quadro por faceta da tabela de facetas. Seção com o
título antigo "Controle terminológico", título de quadro fora da forma (inclusive a forma
antiga `CTn (FCTn)`), número divergente, mais de uma faceta, faceta inexistente, QT repetido
ou tabela sem título MUST reprovar com PROTOCOLO_ILEGIVEL, com mensagem que nomeie a forma
vigente.

#### Scenario: Forma vigente
- **WHEN** a seção "Quadros terminológicos" traz `### QT1 (FCT1)` a `### QT4 (FCT4)`, cada
  um com a sua tabela
- **THEN** a leitura atribui cada tabela à faceta do parêntese

#### Scenario: Número divergente
- **WHEN** a seção traz `### QT2 (FCT3)`
- **THEN** a leitura reprova, nomeando QT2 e FCT3

#### Scenario: Duas facetas no mesmo CT
- **WHEN** a seção traz `### QT2 (FCT2, FCT4)`
- **THEN** a leitura reprova, dizendo que cada QT tem uma única faceta

#### Scenario: Forma CT recusada
- **WHEN** a seção traz `### CT1 (FCT1)`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a forma `### QTn (FCTn)`

#### Scenario: Título antigo da seção
- **WHEN** a seção dos quadros tem o título "Controle terminológico"
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando o título "Quadros
  terminológicos"

#### Scenario: Forma antiga
- **WHEN** uma tabela da seção tem cabeçalho `| FCT1 | pt | en | es |` e nenhum título QT
- **THEN** a leitura reprova, nomeando a forma `### QTn (FCTn)`; a tabela não é ignorada
