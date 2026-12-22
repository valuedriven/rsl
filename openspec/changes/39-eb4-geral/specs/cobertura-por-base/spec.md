## MODIFIED Requirements

### Requirement: Autoteste prova a reprovação por base
O autoteste SHALL injetar, um de cada vez, um defeito no procedimento de busca de uma única base — termo que
só consta do quadro, referência a conjunto `#n` no bloco executado e termo defasado em
relação à seção 3 —, exigindo que a conferência dessa base reprove e que a das demais não
reprove.

#### Scenario: Defeito só na BRAPCI
- **WHEN** o autoteste devolve ao procedimento de busca da BRAPCI um termo que só consta do quadro
- **THEN** a conferência da BRAPCI reprova e as das demais bases passam; outro resultado
  faz o autoteste falhar

#### Scenario: Conjunto devolvido ao bloco
- **WHEN** o autoteste troca o bloco da geral de uma base por um bloco que referencia `#n`
- **THEN** a conferência daquela base reprova e as das demais passam

#### Scenario: Bloco defasado em uma base
- **WHEN** o autoteste troca um termo do bloco executado de uma base por termo fora das
  facetas declaradas
- **THEN** a conferência daquela base reprova e as das demais passam

### Requirement: Expressão executada é bloco literal
Os blocos das expressões que se executam — a geral e as complementares com execução direta — SHALL
ser submetidos como estão. Nenhum desses blocos SHALL referenciar conjunto de busca `#n`;
referência MUST reprovar a conferência daquela base, nomeando base e expressão.

#### Scenario: Bloco composto por conjuntos
- **WHEN** o bloco da geral da WoS é `#5 AND (#3 OR #4) AND PY=(2017-2026)`
- **THEN** a conferência da WoS reprova, nomeando a geral e a referência a conjunto, e as
  demais bases não são afetadas

#### Scenario: Bloco literal
- **WHEN** todos os blocos das expressões que se executam se submetem
  como estão, sem `#n`
- **THEN** essa dimensão não reprova nenhuma base

#### Scenario: Expressão derivada sem bloco
- **WHEN** uma complementar derivada localmente não tem bloco no procedimento de busca
- **THEN** a ausência não reprova, porque a expressão não se executa

### Requirement: Expressão derivada não leva bloco
Expressão derivada que não se executa MUST NOT ter bloco na forma padrão; bloco presente
MUST reprovar a conferência daquela base, nomeando a expressão derivada. A forma longa
declarada é representação não executada e não entra nessa conferência.

#### Scenario: Bloco em expressão derivada
- **WHEN** uma complementar derivada localmente traz um bloco cercado na forma padrão
- **THEN** a conferência daquela base reprova, nomeando a expressão derivada, e as demais
  não são afetadas

### Requirement: Termos do bloco conferem com as facetas declaradas
O conjunto de termos de cada bloco de expressão que se executa SHALL ser o das
strings das facetas que a expressão declara. Operador, campo e valor de filtro MUST NOT
contar como termo. Termo ausente ou termo estranho MUST reprovar a conferência daquela
base, nomeando expressão e termo.

#### Scenario: Bloco defasado por emenda na seção 3
- **WHEN** um termo da STR3 é alterado e o bloco da geral mantém o termo anterior
- **THEN** a conferência daquela base reprova, nomeando o termo ausente e o termo que
  deixou de ser vigente

#### Scenario: Termo estranho no bloco
- **WHEN** um bloco traz termo que não consta de nenhuma faceta declarada nem de filtro
- **THEN** a conferência daquela base reprova, nomeando o termo

#### Scenario: Valor de filtro não é termo
- **WHEN** o bloco traz `DT=(Article OR Review OR "Proceedings Paper" OR "Book Chapter")`
- **THEN** os valores do filtro não contam como termos estranhos

#### Scenario: Operador de proximidade não é termo
- **WHEN** o bloco traz `NEAR/5` ou `W/5` entre grupos de termos
- **THEN** o operador não conta como termo estranho

### Requirement: Consulta acima do teto reprova a base
Com teto numérico, a conferência SHALL medir o comprimento, em caracteres, de cada consulta
executável da base e MUST reprovar só aquela base quando alguma passar do teto, nomeando a
expressão, a consulta, o comprimento e o teto. Consulta executável é cada bloco das
expressões da seção 4, salvo a forma longa e o bloco rotulado como não executado, e cada
consulta da forma curada. Com `nenhum`, a conferência SHALL relatar, sem reprovar, a maior
consulta executável da base, nomeando a expressão e o comprimento; o rótulo da consulta SHALL
aparecer só quando difere do número da expressão.

#### Scenario: Consulta acima do teto
- **WHEN** o procedimento de busca da ERIC declara `teto de caracteres | 1400` e a consulta 4a2 tem 1.450
  caracteres
- **THEN** `buscas validar` reprova a ERIC, nomeando a geral, a consulta `<n>a2`, 1450 e 1400; as demais
  bases não são afetadas

#### Scenario: Consulta no limite
- **WHEN** a maior consulta da base tem exatamente o comprimento do teto declarado
- **THEN** essa dimensão não reprova

#### Scenario: Sem teto
- **WHEN** o procedimento de busca da Scopus declara `teto de caracteres | nenhum`
- **THEN** `buscas validar` relata a maior consulta da Scopus com o comprimento, e o código não
  muda por esse relato

#### Scenario: Rótulo igual ao número da expressão
- **WHEN** a maior consulta da WoS é o bloco da geral, de rótulo igual ao número dela
- **THEN** o relato nomeia a geral e o comprimento, e não traz o rótulo

### Requirement: Conferências leem a fonte
As conferências desta capacidade SHALL ler a estrutura derivada dos arquivos da fonte da
base (`fonte-do-procedimento`), com a situação e o estado calculados
(`estado-calculado-da-sintaxe`), e não o markdown gerado, que se confere só por igualdade
(`geracao-dos-procedimentos`). O campo e o filtro de cada bloco SHALL vir de `[composicao]`
e de `[[criterios]]`, e MUST NOT ser reconhecidos pelo texto do bloco.

#### Scenario: Correspondência com a fonte
- **WHEN** a conferência examina o que antes lia nas seções 1, 2 e 3, nos blocos e na forma
  curada
- **THEN** lê, respectivamente, `[[sintaxe]]` do `adaptador.toml`, `[[criterios]]`,
  `[cobertura]` do `estrategia.toml` e `reducao` do arquivo de termos (`[protocolo] termos`), os blocos compostos pelo gerador e
  `[[curadas]]`

#### Scenario: Campo declarado, não inferido
- **WHEN** o `estrategia.toml` da ERIC declara FCT1 no campo `title`
- **THEN** a conferência trata FCT1 da ERIC como campo `title`, sem ler o prefixo do bloco

#### Scenario: Invariante protege contra gerador errado
- **WHEN** o autoteste faz o compositor omitir um termo da STR3 no bloco da geral de uma base
- **THEN** a conferência "Termos do bloco conferem com as facetas declaradas" reprova só
  aquela base
