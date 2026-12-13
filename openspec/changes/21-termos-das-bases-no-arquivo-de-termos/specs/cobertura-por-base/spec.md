## MODIFIED Requirements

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
- **WHEN** o autoteste faz o compositor omitir um termo da STR3 no bloco de EB4 de uma base
- **THEN** a conferência "Termos do bloco conferem com as facetas declaradas" reprova só
  aquela base
