# Exclusão no ensaio das sementes

## Why

A geral e as complementares levam `AND NOT (STRX)`, mas `termos ensaiar` ignora a STRX. A
semente com termo excluído conta como satisfeita, e o ensaio, que deveria dar limite inferior,
superestima. No instantâneo de 2026-12-14, uma das 15 sementes traz `bloom's taxonomy` no resumo
e nas palavras-chave, e a geral a perderia.

## What Changes

- O ensaio procura os termos da STRX, com as formas de plural dela, nos três campos de cada
  semente, e imprime os achados com a marca do campo.
- A contagem das composições da geral e da restrição às complementares aplica a exclusão. Conta
  só pelo título: só o termo excluído no título nega. Conta pelos três campos: o termo em
  qualquer campo nega. A contagem sem exclusão continua impressa ao lado, para comparação.
- Lista das sementes que a exclusão retira, com o termo e o campo.
- Sem termo em `[excluidos]`, a saída não muda.

## Fora de escopo

- A cobertura lexical pelas facetas âncora: ela mede vocabulário, não expressão.
- Truncamento (`*`), proximidade e campos indexados por base.
- Alterar os termos de `[excluidos]`: a decisão é do pesquisador.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `metadados-das-sementes`: ensaio por campo e composição da geral e da restrição, com a
  exclusão.

## Impact

`src/rsl/sementes.py`, `src/rsl/tabela_de_comandos.py` (ajuda), `src/rsl/autoteste/sementes.py`.
