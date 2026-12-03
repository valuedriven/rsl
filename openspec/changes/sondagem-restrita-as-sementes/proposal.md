# Proposal

## Why

As sondagens de proximidade medem volume, não recall. Para escolher a distância entre as
âncoras falta saber quantas sementes cada uma recupera, e nenhuma consulta de sondagem
restringe o retorno às sementes: a restrição por DOI só existe no diagnóstico da perda.

## What Changes

- Nova transformação da consulta por referência, `sementes = true`: acrescenta, por `AND`,
  o grupo dos DOIs das sementes esperadas na base, com o modelo `[composicao] doi` da fonte.
- Consulta só com `sementes = true`, sem `texto` nem `expressao`: o grupo dos DOIs sozinho,
  controle que dá quantas sementes a base devolve pelo DOI.
- O roteiro lista as sementes incluídas e as esperadas sem DOI, que ficam fora.
- Recusas: base sem `[composicao] doi`; nenhuma semente esperada com DOI.

**Fora de escopo:** identificar quais sementes voltaram (o retorno é contagem; a
identificação segue por exportação ou `aderencia medir`); medir o agrupamento de DOIs por
`OR` (PD40); escolher a distância, que é decisão do pesquisador; sondagens novas no roteiro
das bases.

## Capabilities

### New Capabilities

- Nenhuma.

### Modified Capabilities

- `sondagens-por-base`: consulta restrita às sementes e consulta só com as sementes.

## Impact

`fonte.py`, `procedimentos.py`, `gramatica.py`, `busca/anatomia.py` (montagem compartilhada),
autoteste e skill `sondar-base`.
