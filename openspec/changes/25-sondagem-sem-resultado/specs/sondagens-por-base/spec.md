## ADDED Requirements

### Requirement: Sondagem sem resultado relatada
`buscas validar` SHALL relatar cada sondagem da base sem resultado vigente no bloco de
resultados, de sintaxe ou de retorno, nomeando-a, na ordem das sondagens da §7. A sondagem com
resultado vigente MUST NOT ser relatada. O relato MUST NOT alterar o código de saída, respeita
`--base` e sai também em `--json`.

#### Scenario: Sondagem de retorno pendente
- **WHEN** a SD11 da WoS declara `apura = "retorno"` e não tem resultado no bloco de resultados
- **THEN** `buscas validar` relata a SD11 da WoS como sondagem sem resultado registrado, e o
  código de saída é o mesmo sem esse relato

#### Scenario: Sondagem de sintaxe pendente
- **WHEN** uma sondagem de sintaxe da ERIC, com elemento, não tem resultado no bloco de
  resultados
- **THEN** `buscas validar` relata essa sondagem como sem resultado registrado

#### Scenario: Sondagem registrada
- **WHEN** a SD9 da WoS tem resultado vigente no bloco de resultados
- **THEN** `buscas validar` não relata a SD9 como sem resultado registrado

#### Scenario: Restrição à base
- **WHEN** a WoS e a Scopus têm sondagem sem resultado e se executa
  `buscas validar --base scopus`
- **THEN** só a sondagem da Scopus é relatada

### Requirement: Orientação da sondagem sem resultado
Quando o bloco RELATOS de `buscas validar` trouxer sondagem sem resultado registrado, SHALL
terminar com uma só orientação para o tipo, que nomeia `buscas sondar --base <sigla>
--sondagem <SDn>` para o roteiro e o registro por `--retorno` ou pela folha (`--folha`,
`--lote`). A orientação MUST NOT alterar o código de saída.

#### Scenario: Orientação da sondagem pendente
- **WHEN** o bloco RELATOS traz duas sondagens sem resultado registrado
- **THEN** o bloco termina com uma só orientação para elas, que nomeia `buscas sondar`,
  `--retorno` e a folha

### Requirement: Autoteste prova o relato da sondagem sem resultado
O autoteste SHALL provar os cenários de "Sondagem sem resultado relatada" e SHALL falhar se
o relato deixar de considerar a sondagem de retorno.

#### Scenario: Relato restrito à sintaxe
- **WHEN** o relato da sondagem sem resultado passa a considerar só as sondagens de sintaxe
- **THEN** o caso da sondagem de retorno pendente falha
