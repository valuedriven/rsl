# Proposal

## Why

`autoteste executar` leva cerca de 11 minutos e imprime 2.000 linhas para 2.068 casos. Dez
grupos concentram 84% do tempo, recomputando o projeto a cada asserção; o volume esconde as
falhas e desencoraja rodar a bateria após cada alteração.

## What Changes

- O autoteste reusa um estado por grupo em `panorama`, `--json`,
  `panorama: resumo e falhas` e `indicadores`; as variantes derivam do estado em vez de
  repetir `S.coletar`, `I.calcula` e `avaliar`.
- Primitivas puras ganham cache por conteúdo: casamento de termos, cobertura e derivação de
  base, leitura de exportação e calibração compartilhada, com prova de invalidação.
- `autoteste executar` fica silencioso por padrão; `--detalhado` mostra os casos aprovados.
- `--grupo CHAVE` restringe a execução e termina PARCIAL; `--tempo` relata o custo por grupo.
- Nenhum caso é removido; o portão de coerência não muda.

## Fora de escopo

Paralelizar grupos; apagar, fundir ou afrouxar casos; trocar os dados reais da prova
principal por sintéticos; mudar a regra de cada conferência.

## Capabilities

### New Capabilities

### Modified Capabilities

- `interface-de-comando`: saída e opções de `autoteste executar`.

## Impact

`src/rsl/autoteste/*`, `src/rsl/coerencia.py`, `src/rsl/busca/derivacao.py`,
`src/rsl/busca/indicadores.py`, `src/rsl/avaliacao/estado.py`,
`src/rsl/avaliacao/registro.py`, `src/rsl/__main__.py` e a spec `interface-de-comando`.
Ordem: antes de `refatoracao-terminologica`.
