# Proposta: revisão das saídas das conferências

## Why

A saída de `buscas validar` é difícil de ler: cobertura completa em oito linhas, a base
repetida em cada linha, a medida misturada ao que pede ação e o bloco RELATOS sem
orientação. Seis sondagens de retorno são relatadas como "sem elemento" sem motivo.

## What Changes

- O bloco RELATOS de `protocolo validar` e de `buscas validar` termina com a orientação.
- A forma textual dos dois comandos agrupa os achados por base, põe a ação antes da medida
  e quebra a linha longa com recuo. O `--json` não muda.
- A cobertura completa vira uma linha por base, e a incompleta omite as contagens zeradas.
- O relato do teto não repete o rótulo igual ao número da expressão.
- O campo `apura = "retorno"` marca a sondagem que mede volume. Sem elemento, ela não gera
  relato; com elemento, reprova.

**Fora de escopo:** as saídas de `avaliacao`, do catálogo e da contagem do corpus; o
relatório descritivo do protocolo; a nova sondagem do comprimento da consulta.

## Capabilities

### New Capabilities

### Modified Capabilities
- `leitura-do-protocolo`: a orientação nos dois comandos e na sondagem sem elemento.
- `interface-de-comando`: a forma textual dos blocos de achados.
- `cobertura-por-base`: os relatos da cobertura e do teto.
- `sondagens-por-base`: o campo `apura`.

## Impact

`coerencia.py`, `achados.py` e `adaptadores/` (esquema e pasta); autotestes `validacao`,
`derivado` e `procedimentos`; `sondagens.toml` da WoS e da Scopus.
