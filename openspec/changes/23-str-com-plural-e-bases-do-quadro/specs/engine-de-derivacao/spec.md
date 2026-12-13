## REMOVED Requirements

### Requirement: Engine produz a string genérica a partir da STR visual
**Reason**: A STR passa a trazer formas de plural (`geracao-das-strings`). Se o engine
continuasse a partir dela, o plural chegaria duplicado à base com plural explícito e chegaria
indevidamente à base que lematiza.
**Migration**: Requisito "Engine produz a string genérica a partir do quadro".

## ADDED Requirements

### Requirement: Engine produz a string genérica a partir do quadro
O engine SHALL consumir os termos do quadro de cada faceta, nos idiomas do quadro e menos os
subsumidos, na regra de `geracao-das-strings`, e produzir uma string genérica independente
de base, preservando todos esses termos e aplicando só transformações de forma. A string
genérica MUST NOT conter campo, filtro, operador de proximidade nem qualquer sintaxe de base.

#### Scenario: Termos preservados
- **WHEN** o QT3 traz `prática educacional` e `práticas educacionais`
- **THEN** a string genérica de FCT3 contém as duas formas, com a forma original preservada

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
- **WHEN** a STR2 traz `"trilhas de aprendizagem"`, e a base declara plural pela lematização
  em pt, com lematização medida
- **THEN** a string da base traz `trilha de aprendizagem` e não traz
  `trilhas de aprendizagem`

#### Scenario: Base com plural explícito
- **WHEN** a STR2 traz `"trilhas de aprendizagem"`, e a base declara plural explícito em pt
- **THEN** a string da base traz `trilhas de aprendizagem` uma única vez

#### Scenario: Strings das bases inalteradas
- **WHEN** a STR passa a trazer as formas de plural, sem outra mudança no quadro, no arquivo
  de termos ou nos procedimentos
- **THEN** `buscas gerar` não acusa diferença em nenhuma base

## MODIFIED Requirements

### Requirement: Ordenação e composição genérica
O engine SHALL manter a ordem determinística dos termos da string genérica — a ordem dos
termos do quadro na STR, sem as formas de plural — e SHALL compor as expressões genéricas a
partir das strings genéricas das facetas. A composição genérica MUST NOT aplicar campo,
filtro ou sintaxe de base.

#### Scenario: Composição genérica
- **WHEN** o protocolo declara `EB4 = STR1 AND STR2 AND (STR3 OR STR4)`
- **THEN** o engine produz a composição genérica correspondente, com as strings genéricas no
  lugar das STRs e sem sintaxe de base

#### Scenario: Ordem determinística
- **WHEN** o engine roda duas vezes com a mesma entrada
- **THEN** a string genérica e a composição são idênticas
