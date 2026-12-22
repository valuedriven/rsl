# engine-de-derivacao Specification

## Purpose

Transformar a STR visual, que é a leitura básica do controle terminológico, numa string
genérica independente de base, com as derivações de forma que qualquer adaptador pode usar.

## Requirements

### Requirement: Padrão reconhecido gera variantes marcadas
O engine SHALL reconhecer os padrões de locução do idioma — `N+ADJ`, `N+PREP+N` e `ADJ+N` —
e gerar as formas equivalentes possíveis **no mesmo idioma do termo**. Cada forma gerada
SHALL ser marcada com a origem (`singular`, `padrão N+PREP+N`, `padrão ADJ+N` ou equivalente)
e com o estado de revisão. A forma original MUST NOT ser sobrescrita.

#### Scenario: N+ADJ deriva N+PREP+N
- **WHEN** o quadro da faceta das práticas do processo de ensino-aprendizagem traz `prática educacional` em pt, no padrão `N+ADJ`
- **THEN** a string genérica traz `prática de ensino` como variante marcada, além de
  `prática educacional`

#### Scenario: ADJ+N deriva N+PREP+N
- **WHEN** o quadro da faceta das práticas do processo de ensino-aprendizagem traz `educational practice` em en, no padrão `ADJ+N`
- **THEN** a string genérica traz `practice of education` como variante marcada, além de
  `educational practice`

#### Scenario: Variante não substitui a original
- **WHEN** o engine gera uma variante de padrão para um termo
- **THEN** a forma original continua na string genérica e no QT

### Requirement: Indecição não vira fato
Quando o padrão não for reconhecível sem ambiguidade, o engine MUST manter a forma original
e registrar o termo como `indeterminado`. O engine MUST NOT inventar variante para composto,
gerúndio, locução com preposição que muda o núcleo ou termo de classe ambígua.

#### Scenario: Composto
- **WHEN** o quadro da faceta do domínio educacional traz `ensino-aprendizagem`
- **THEN** a string genérica mantém `ensino-aprendizagem` e não gera variante de padrão

#### Scenario: Locução ambígua
- **WHEN** o quadro da faceta dos fatores situacionais traz `fator de rendimento escolar`
- **THEN** a string genérica mantém a forma e registra `indeterminado`

### Requirement: Ordenação e composição genérica
O engine SHALL manter a ordem determinística dos termos da string genérica — a ordem dos
termos do quadro na STR, sem as formas de plural — e SHALL compor as expressões genéricas a
partir das strings genéricas das facetas. A composição genérica MUST NOT aplicar campo,
filtro ou sintaxe de base.

#### Scenario: Composição genérica
- **WHEN** o protocolo declara uma expressão com a composição das STRs de quatro facetas, em conjunção e em disjunção entre parênteses
- **THEN** o engine produz a composição genérica correspondente, com as strings genéricas no
  lugar das STRs e sem sintaxe de base

#### Scenario: Ordem determinística
- **WHEN** o engine roda duas vezes com a mesma entrada
- **THEN** a string genérica e a composição são idênticas

### Requirement: Engine não altera QT nem STR visual
O engine SHALL ser somente leitura sobre o QT e a STR visual. A saída do engine MUST NOT
alterar o protocolo, a STR visual nem o arquivo de exceções.

#### Scenario: Entrada intacta
- **WHEN** o engine produz a string genérica
- **THEN** o QT e a STR visual permanecem iguais aos da entrada

### Requirement: Autoteste prova o engine
O autoteste SHALL provar a derivação de padrão, a preservação da forma original, a recusa de
derivação no indecidível e a ausência de sintaxe de base.

#### Scenario: Padrão desligado
- **WHEN** a derivação de padrão é desligada, o caso de `N+ADJ` falha
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Base no engine
- **WHEN** uma sigla de base aparece na saída da string genérica
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Engine produz a string genérica a partir do quadro
O engine SHALL consumir os termos do quadro de cada faceta, nos idiomas do quadro e menos os
subsumidos, na regra de `geracao-das-strings`, e produzir uma string genérica independente
de base, preservando todos esses termos e aplicando só transformações de forma. A string
genérica MUST NOT conter campo, filtro, operador de proximidade nem qualquer sintaxe de base.

#### Scenario: Termos preservados
- **WHEN** o quadro da faceta das práticas do processo de ensino-aprendizagem traz `prática educacional` e `práticas educacionais`
- **THEN** a string genérica da faceta das práticas do processo de ensino-aprendizagem contém as duas formas, com a forma original preservada

#### Scenario: Sem sintaxe de base
- **WHEN** a string genérica é produzida para qualquer faceta
- **THEN** ela não contém `TS=`, `TITLE-ABS-KEY`, `abstract:` nem outro campo de base

#### Scenario: Mesma string para bases diferentes
- **WHEN** o engine roda com o mesmo QT para duas bases
- **THEN** a string genérica é a mesma, porque o engine não conhece a base

### Requirement: Plural da STR não chega à base
A string de cada base MUST NOT depender das formas de plural que a STR traz. O plural da base
SHALL vir só da estratégia que ela declara em `[cobertura] plural` (`adaptador-de-base`).

#### Scenario: Base que lematiza
- **WHEN** a STR da faceta do domínio educacional traz `"trilhas de aprendizagem"`, e a base declara plural pela lematização
  em pt, com lematização medida
- **THEN** a string da base traz `trilha de aprendizagem` e não traz
  `trilhas de aprendizagem`

#### Scenario: Base com plural explícito
- **WHEN** a STR da faceta do domínio educacional traz `"trilhas de aprendizagem"`, e a base declara plural explícito em pt
- **THEN** a string da base traz `trilhas de aprendizagem` uma única vez

#### Scenario: Strings das bases inalteradas
- **WHEN** a STR passa a trazer as formas de plural, sem outra mudança no quadro, no arquivo
  de termos ou nos procedimentos
- **THEN** `buscas gerar` não acusa diferença em nenhuma base
