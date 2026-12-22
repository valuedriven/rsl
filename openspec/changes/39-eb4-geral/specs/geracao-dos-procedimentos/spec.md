## MODIFIED Requirements

### Requirement: Composição dos blocos de expressão
O bloco de cada expressão que se executa SHALL ser a composição do protocolo, com:
- o grupo de cada faceta entre parênteses;
- a proximidade de `[composicao]` entre as âncoras;
- as cláusulas de `[[criterios]]` com `destino = "consulta"`.

Expressão derivada que não se executa MUST NOT ter bloco.

#### Scenario: Filtros da seção 2
- **WHEN** a fonte da WoS declara CE1 com `destino = "consulta"` e `clausula =
  "PY=(2017-2026)"`, e um critério com `destino = "variante"`
- **THEN** os blocos das expressões que se executam trazem `AND PY=(2017-2026)`, com o `AND` posto pela
  composição, e a cláusula da variante não entra em bloco nenhum

#### Scenario: Derivada sem bloco
- **WHEN** uma complementar é derivada localmente
- **THEN** a subseção dela não tem bloco cercado

### Requirement: Consultas de campo e subconjuntos
Com `[[consultas_de_campo]]`, cada expressão executada SHALL ser escrita como uma consulta
por entrada, rotulada `<n><letra>`, com a faceta indicada na string e no campo declarados.
As demais facetas ficam iguais em todas as consultas. O subconjunto SHALL trazer só os
termos que declara. Termo de subconjunto ou de forma radical que não está na STR da faceta,
nem é subsumido por termo dela, MUST reprovar a base.

#### Scenario: Duas consultas de campo
- **WHEN** a fonte da ERIC declara `a` = STR1 em `title` e `b` = STR1b em `abstract`, com
  `disjuncao = "em_linha"`
- **THEN** a geral é escrita nas consultas `<n>a…` e `<n>b…`, com a faceta FCT2 idêntica em todas

#### Scenario: Disjunção em consultas separadas
- **WHEN** a fonte da ERIC declara as consultas de campo `a` e `b` e `[composicao] disjuncao
  = "consultas_separadas"`, e a expressão é `STR1 AND STR2 AND (STR3 OR STR4)`
- **THEN** a expressão é escrita nas consultas `<n>a`, `<n>b`, `<n>c` e `<n>d`, uma por par de consulta de
  campo e alternativa da disjunção, rotuladas "<rótulo da consulta de campo> × <rótulo da
  faceta>"; a disjunção não aparece dentro de nenhuma consulta

### Requirement: Procedimento editado à mão reprova
`buscas validar` SHALL gerar em memória o procedimento de cada base e reprovar a base
cujo arquivo gravado difere. A reprovação nomeia a base, a primeira linha divergente e
`buscas gerar --base <base> --gravar` como correção. As demais bases não são afetadas.

#### Scenario: Termo acrescentado à mão
- **WHEN** alguém acrescenta à mão um termo ao bloco da geral do procedimento da Scopus
- **THEN** `buscas validar` reprova a Scopus, nomeando a linha e `buscas gerar --base scopus --gravar`; as demais bases passam

#### Scenario: Prosa editada no procedimento
- **WHEN** alguém corrige uma ressalva diretamente no procedimento da WoS
- **THEN** `buscas validar` reprova a WoS; a correção tem de ir a `ressalvas` na fonte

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
- **THEN** o bloco da geral termina com `AND NOT TITLE-ABS-KEY("child rearing" OR "child
  rearings")`, antes das cláusulas de critério, e o de cada complementar que se executa também

#### Scenario: Partição com exclusão
- **WHEN** a geral de uma base é partida em duas consultas pelo teto de caracteres
- **THEN** as duas consultas trazem o grupo de exclusão inteiro, e o teto conta os caracteres
  dele

#### Scenario: Sem termo excluído
- **WHEN** não há STRX
- **THEN** os blocos não trazem negação, e o procedimento é o mesmo gerado antes desta
  capacidade

### Requirement: Esqueleto único
Todo procedimento gerado SHALL ter o mesmo esqueleto, declarado na gramática:
- os títulos e a sua ordem;
- o separador entre seções;
- as colunas das tabelas;
- o formato do título de cada expressão, `### EBn (<função>)`;
- a linha `- Execução: <forma>`.

A subseção opcional SHALL aparecer só quando há dado ou campo de `[prosa]` que a alimente. Número
calculado (de consultas, de termos, de partes) MUST NOT aparecer em prosa. O rótulo "parte k
de n" das partições é a única exceção.

#### Scenario: Subseção sem fonte
- **WHEN** a fonte da Scopus não tem `[prosa] estrategia_de_proximidade`
- **THEN** o procedimento da Scopus não tem a subseção "Estratégia de proximidade"

#### Scenario: Linha condicionada ao estatuto
- **WHEN** uma fonte declara as complementares como derivadas que não se executam
- **THEN** o procedimento não traz a linha de fidelidade, que só existe quando alguma
  expressão do estatuto de fidelidade se executa
