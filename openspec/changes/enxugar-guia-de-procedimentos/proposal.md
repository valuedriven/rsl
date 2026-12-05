# Proposal

## Why

Sob `Script:` e `Script principal:`, o guia repete em várias linhas a sinopse e o
comportamento que estão na ajuda (`-h`) e na spec, sem conferência que os ligue. E
`busca derivar` cumpre três papéis em três passos.

## What Changes

- Subitem de script em uma linha: caminho, opções que distinguem o uso e papel no passo,
  sem placeholder, valor de opção, colchete ou reticência; a conferência reprova o resto.
- O que só a descrição longa tiver vai para a ajuda antes de sair do guia.
- **BREAKING** — `busca derivar` grava só as contagens; `registros derivar` grava os
  registros, e `triagem derivar`, a ordem de triagem, com o conteúdo de antes.

Fora de escopo: passos; subitens `Fonte`, `Ordem`, `Skill` e `Apoio`; renomear outros
comandos (`padronizar-comandos`); bloco gerado; desmembrar comando com o mesmo papel em
dois passos (`busca obter`).

## Capabilities

### New Capabilities

### Modified Capabilities
- `catalogo-de-apoio`: linha única e citação sem sinopse.
- `derivacao-das-expressoes`: uma ação por saída.
- `interface-de-comando`: dois comandos canônicos novos.

## Impact

Guia, catálogo, gramática, parser e ajuda, derivação, autoteste, `README.md`, skill
`controlar-duplicatas`, `docs/avaliacao.toml`.
