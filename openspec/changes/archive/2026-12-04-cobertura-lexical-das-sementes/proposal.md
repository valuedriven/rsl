# Proposal

## Why

O ensaio seco mostra os termos por semente, mas não entrega a taxa agregada das facetas
âncora. Sem ela, a decisão sobre o vocabulário das âncoras não tem número; e chamar essa
taxa de "aderência" a confundiria com o recall de `aderencia medir`, que é comparado ao
limiar de 80%.

## What Changes

- `aderencia ensaiar` passa a imprimir o bloco **cobertura lexical** (termo sintético): por
  faceta âncora e pela conjunção das âncoras, o número e a proporção de sementes com ao
  menos um termo da STR no título, nas palavras-chave ou no resumo, sobre todas as
  sementes, com a variante "só título" e a lista das que falham.
- As âncoras e as facetas vêm do protocolo; a medida não se compara ao limiar de aderência
  e não grava arquivo.
- O termo e a distinção propagam-se à ajuda, a `docs/procedimentos.md`, às skills, às specs
  e ao bloco gerado do catálogo.

**Fora de escopo:** executar buscas, acessar rede, alterar `aderencia medir` ou
`aderencia diagnosticar`, o limiar, os critérios, as sementes ou as STRs; criar indicador
no dossiê ou no relatório.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `metadados-das-sementes`: novo requisito de cobertura lexical no ensaio seco.
- `derivacao-das-expressoes`: facetas e âncoras do instrumento vêm do protocolo.
- `interface-de-comando`: ajuda e cenário do ensaio seco com o bloco novo.

## Impact

`src/rsl/sementes.py`, `src/rsl/__main__.py`, `docs/procedimentos.md`,
`openspec/specs/metadados-das-sementes/`, `openspec/specs/derivacao-das-expressoes/`,
`openspec/specs/interface-de-comando/`,
`.agents/skills/definir-conjunto-semente/SKILL.md` e
`.agents/skills/avaliar-busca/SKILL.md`.
