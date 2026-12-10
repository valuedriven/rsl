# Proposta

## Why

Para saber como uma expressão vira consulta numa base é preciso atravessar `fonte.py`,
`derivado.py` (só memo) e `procedimentos.py`, que mistura o interpretador `Composicao`, o
render do procedimento, os roteiros e `base iniciar`. O autoteste de procedimentos testa por
dentro (28 monkeypatches).

## What Changes

- `src/rsl/adaptadores/`: pasta da base, esquema do adaptador, `Composicao`, memo e render do
  `procedimento.md` atrás de uma interface única por sigla.
- `derivado.py` deixa de existir; `busca/leitores.py` (RIS, WoS, CSV) entra no pacote.
- O seam é o `adaptador.toml` de cada base: um interpretador, N arquivos de dados. Nenhum
  módulo por base.
- O autoteste atravessa a interface por sigla.

Refatoração sem efeito sobre comportamento: saídas e mensagens idênticas.

## Fora de escopo

- Gerador de string em código por base (contraria `engine-e-adaptador`, arquivada).
- Registro da coleta na pasta da base (05).
- Esquema dos arquivos do protocolo (04).
