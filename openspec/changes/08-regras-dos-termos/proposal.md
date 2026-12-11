# Proposta

## Why

As regras de consistência do quadro terminológico (sincronia, equivalência, classificação,
repetição, duplicata e formas entre idiomas) estão em `coerencia.py`, mas quem as usa é
`termos/*`. Já `coerencia.py` depende de `termos.decisao`. Os dois se importam um ao outro
dentro de funções para não formar ciclo no carregamento. Para entender uma conferência dos
termos, é preciso ler os dois lados.

## What Changes

- As regras de consistência do QT passam para um módulo do pacote `termos`. `termos/*`
  passa a usá-las sem import tardio, e `coerencia.py` deixa de importar `termos`.
- `Resultado` vai para `achados`, ao lado de `Problema` e `Relato`.
- O autoteste passa a trocar as regras no novo dono.

Refatoração sem efeito sobre comportamento.

## Fora de escopo

- Unificar as normalizações de termo (`normaliza_termo`, `grafia_entre_idiomas`, a flexão da
  cobertura, a semelhança da busca em tesauro e a caixa da padronização). Cada uma tem
  finalidade própria, e as duas primeiras são decisões do pesquisador (2026-12-01 e
  2026-12-07).
- Mudar regra, mensagem, comando ou código de saída.
- Separar impressão e regra em `termos/validacao.py`.
- As demais conferências de `coerencia.py` (expressões, caminhos, pastas, bases).

## Impact

Depois da 06 arquivada. É independente da 07. Atinge `coerencia`, `termos/*`, `achados` e o
autoteste dos termos.
