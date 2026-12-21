# Proposta

## Why

A change 37 tirou o ano do `DP` do ERIC pelos quatro primeiros dígitos. O ERIC põe às vezes o
número do artigo antes do ano (`e12809 2024`, `Article 1263006 2017`), e o leitor lê 1280 ou
1263. Como o recorte de ano do ERIC é local, pelo ano lido, o registro com ano errado sai do
corpus indevidamente.

## What Changes

- O ano do `.nbib` passa a ser o último número de quatro dígitos entre 1900 e 2099 do `DP`;
  sem ele, fica vazio.

Fora de escopo: os demais campos e leitores; a importação da rodada de 21/12/2026.

## Capabilities

### New Capabilities

### Modified Capabilities
- `derivacao-das-expressoes`: o requisito "Leitura MEDLINE da exportação do ERIC" muda a regra do ano.

## Impact

`src/rsl/adaptadores/leitores.py` (`le_nbib`) e o caso `leitor_nbib` do grupo `busca` do
autoteste.
