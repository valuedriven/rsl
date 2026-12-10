# Proposta

## Why

A linha de comando tem 30 grupos, 16 com um verbo só, e flags homônimas com contratos
diferentes: `--force` rebaixa a cópia do Zotero e não força gravação; `--lote`, `--retorno`,
`--exportacao` e `--data-hora` mudam de forma ou de regra por comando; a base é `sigla` num
lugar e `base` noutro; `--substituir` existe só com `--folha`. `catalogo` importa o parser
do ponto de entrada.

## What Changes

- **BREAKING** Grupos pelas entidades: protocolo, termos, busca `<sigla>`, avaliação, corpus,
  gestão.
- **BREAKING** Uma regra por flag: `--gravar` como único verbo de escrita; nome próprio para
  rebaixar a cópia; `<sigla>` sempre posicional; `--json` em todo `mostrar` e `validar`.
- A tabela de comandos sai do ponto de entrada; `catalogo` a lê sem importá-lo.
- Skills, guia e specs passam a citar os comandos novos.

## Decisão pendente do pesquisador

Reabrir `padronizar-comandos` e `namespace-de-comandos-e-skills` (arquivadas), e o
agrupamento final.

## Fora de escopo

- Comportamento de cada subcomando além do nome e das flags.

## Dependência

01 a 05, para agrupar sobre a estrutura já assentada.
