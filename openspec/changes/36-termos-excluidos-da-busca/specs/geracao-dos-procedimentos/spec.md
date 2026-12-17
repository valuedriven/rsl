## ADDED Requirements

### Requirement: Exclusão na consulta da base
Com a STR de exclusão presente, o bloco de toda expressão que se executa e toda consulta de
partição SHALL terminar com a negação da base aplicada ao grupo de exclusão: `AND NOT (…)` ou
`NOT (…)`, com o grupo entre parênteses, ou, com o prefixo `-`, o prefixo em cada termo. O
grupo de exclusão SHALL ser composto como o de uma faceta (requisito "Composição dos blocos de
string por faceta"), com o campo, a forma e as aspas declarados para a negação, e sem
variante de padrão. Na partição pelo teto de caracteres, a exclusão SHALL entrar inteira em
cada consulta, e MUST NOT ser partida. O procedimento SHALL ter um bloco de string para a STRX.

#### Scenario: Scopus com exclusão
- **WHEN** a STRX traz `"child rearing"` e a Scopus declara negação `AND NOT` em
  `TITLE-ABS-KEY`
- **THEN** o bloco de EB4 termina com `AND NOT TITLE-ABS-KEY("child rearing" OR "child
  rearings")`, antes das cláusulas de critério, e o de EB5 também

#### Scenario: Partição com exclusão
- **WHEN** a EB4 de uma base é partida em duas consultas pelo teto de caracteres
- **THEN** as duas consultas trazem o grupo de exclusão inteiro, e o teto conta os caracteres
  dele

#### Scenario: Sem termo excluído
- **WHEN** não há STRX
- **THEN** os blocos não trazem negação, e o procedimento é o mesmo gerado antes desta
  capacidade

### Requirement: Exclusão sem negação verificada reprova
Com a STR de exclusão presente, `buscas gerar` MUST reprovar a base cuja capacidade `negacao`
não esteja documentada nem medida, ou que não declare `[composicao] negacao`, sem gravar o
procedimento. A ação corretiva SHALL nomear a base e dizer que a negação deve ser declarada e
verificada na fonte oficial ou por sondagem. Sem STR de exclusão, a capacidade `negacao` MUST
NOT ser exigida.

#### Scenario: Brapci sem negação
- **WHEN** a STRX existe e a Brapci não declara negação
- **THEN** `buscas gerar --base brapci` sai com REPROVADO, sem gravar, nomeando a Brapci e a
  negação a declarar e verificar

#### Scenario: ERIC com negação não medida
- **WHEN** a STRX existe e a negação do ERIC está não verificada
- **THEN** `buscas gerar --base eric` sai com REPROVADO, indicando a sondagem da negação

#### Scenario: Base sem negação e sem exclusão
- **WHEN** não há STRX e a WoS não declara negação
- **THEN** `buscas gerar --base wos` não reprova por isso
