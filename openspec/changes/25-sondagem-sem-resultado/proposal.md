# Proposal

## Why

A change 24 deixou de relatar como "sem elemento" a sondagem de retorno. Esse relato fazia, na
prática, o papel de lista de pendências do `buscas validar`, mas misturava duas coisas: a
sondagem malformada e a sondagem ainda não executada. Hoje, a sondagem sem resultado
registrado não aparece em `buscas validar`; só aparece na §7 do procedimento e na folha de
`buscas sondar --folha`.

## What Changes

- `buscas validar` relata, sem reprovar, cada sondagem sem resultado vigente no bloco de
  resultados do `sondagens.toml` da base, seja de sintaxe ou de retorno.
- O relato tem tipo de achado próprio e orientação: `buscas sondar --base <sigla> --sondagem
  <SDn>` para o roteiro, e o registro por `--retorno` ou pela folha e `--lote`.
- O relato sai também em `--json` e respeita `--base`.

Fora de escopo: reprovar pela sondagem pendente; mudar a §7 do procedimento, a folha de
sessão ou o relato "sem elemento"; executar ou registrar as sondagens pendentes da WoS e da
Scopus.

## Capabilities

### New Capabilities

### Modified Capabilities
- `sondagens-por-base`: novo requisito para o relato da sondagem sem resultado registrado em
  `buscas validar`, com orientação, e a prova no autoteste.

## Impact

`src/rsl/coerencia.py` (`relatos_bases`), `src/rsl/achados.py` (tipo e orientação),
`src/rsl/tabela_de_comandos.py` (ajuda de `buscas validar`), autoteste (`procedimentos`,
`validacao`).
