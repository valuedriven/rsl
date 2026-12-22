## ADDED Requirements

### Requirement: Exclusão no ensaio
Quando o protocolo declara termo em `[excluidos]`, `termos ensaiar` SHALL procurar os termos da
STR de exclusão, com as formas de plural que ela traz, no título, nas palavras-chave e no resumo
de cada semente, e imprimir cada termo encontrado com o campo. Nas composições da geral e da restrição às complementares, a semente com termo excluído
SHALL deixar de satisfazer a composição: na conta só pelo título, quando o termo excluído está no
título; na conta pelos três campos, quando está em qualquer deles. O relato SHALL trazer, ao lado
de cada contagem com a exclusão, a mesma contagem sem ela, e SHALL listar as sementes que a
exclusão retira, com o termo e o campo.

#### Scenario: Termo excluído no resumo
- **WHEN** o resumo de uma semente que satisfaz a composição da geral pelos três campos traz
  `bloom's taxonomy`, termo da STR de exclusão, e o título não o traz
- **THEN** o ensaio imprime o termo com a marca do resumo; a semente não entra na contagem da
  geral pelos três campos com a exclusão, entra na contagem sem ela, e é listada entre as que a
  exclusão retira, com o termo e o campo

#### Scenario: Termo excluído fora do título não afeta a conta só pelo título
- **WHEN** a semente satisfaz a composição só pelo título e o termo excluído aparece só nas
  palavras-chave
- **THEN** ela continua na contagem só pelo título com a exclusão

#### Scenario: Restrição não confunde exclusão com perda da restrição
- **WHEN** a semente satisfaz a composição da geral e a de uma complementar, e traz termo
  excluído
- **THEN** ela é listada entre as que a exclusão retira e não entre as que a restrição perderia

#### Scenario: Sem termo excluído
- **WHEN** `[excluidos]` não traz termo
- **THEN** a saída do ensaio não traz linha sobre a exclusão e as contagens são as de hoje

#### Scenario: Cobertura lexical sem exclusão
- **WHEN** a semente traz termo excluído e termo de cada faceta âncora
- **THEN** a cobertura lexical pelas facetas âncora a conta
