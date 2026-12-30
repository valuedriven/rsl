# Proposal

## Why

A fidelidade de uma base retira do conjunto derivado o registro que outra base, lida antes, também
trouxe. A execução direta não sofre esse desconto, e o registro comum às duas conta como
divergência. A derivação local da Scopus sai reprovada por isso, e a decisão de abandoná-la
se apoiaria num artefato do cálculo.

## What Changes

- O conjunto derivado de uma base passa a reunir todos os registros da geral dela que satisfazem a
  complementar, estejam ou não em outra base.
- A medida deixa de depender de quais outras bases têm execução registrada e da ordem de leitura.
- O autoteste ganha um caso que reprova a volta do desconto.

Fora de escopo:

- a deduplicação entre bases na derivação, na contagem, na ordem de filtragem e na recuperação;
- o limiar `divergencia_fidelidade`;
- a divergência que resta na ERIC, que não vem só deste defeito;
- a contenção violada na WoS;
- strings, proximidade e amostras da sensibilidade.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `derivacao-das-expressoes`: a fidelidade por base conta o registro comum a outra base, e o
  autoteste o prova.

## Impact

`src/rsl/busca/fidelidade.py` e `src/rsl/autoteste/busca.py`. Mudam os valores de fidelidade em
`indicadores medir`, `indicadores gerar` e no dossiê; saídas e códigos seguem iguais.
