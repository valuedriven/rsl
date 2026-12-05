# Proposal

## Why

O guia de procedimentos descreve, sob `Script:` e `Script principal:`, o comportamento dos
comandos em várias linhas, repetindo a ajuda (`-h`) e a spec de cada um. Nenhuma conferência
liga essa descrição ao comando, que pode mudar sem que o guia reprove. O guia deve dizer
para que o comando serve no passo; o comportamento fica na ajuda e na spec.

## What Changes

- Cada subitem `Script:` e `Script principal:` do guia passa a ter uma linha só: o comando e
  uma frase sobre o seu papel no passo.
- A conferência do catálogo reprova subitem de script com linha de continuação, nomeando o
  passo e o comando.
- A informação da descrição longa ausente da ajuda vai para a ajuda antes de sair do guia.
- A introdução do guia deixa de dizer que a sinopse é transcrita da ajuda.

Fora de escopo: estrutura de módulos, etapas e passos; subitens `Fonte`, `Ordem`, `Skill` e
`Apoio`; nomes de comandos e de skills (change futura de padronização da CLI); bloco gerado
do catálogo; divisão de `busca derivar`.

## Capabilities

### New Capabilities

### Modified Capabilities
- `catalogo-de-apoio`: subitem de script do guia restrito a uma linha, com reprovação e
  autoteste.

## Impact

`docs/procedimentos.md`, leitor e conferência do catálogo, gramática exibida por
`documentos gramatica`, autoteste do catálogo e texto de ajuda de comandos cuja descrição no
guia traga informação ausente da ajuda.
