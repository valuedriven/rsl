# Proposal

## Why

O caminho crítico está nas ações manuais entre as bases e o `rsl`: registro digitado,
leitura decidida à mão, regeneração encadeada à mão e falso alarme no diagnóstico.

## What Changes

- Sondagens registradas em lote, por folha de sessão, com tudo ou nada.
- Execuções importadas por manifesto, de forma sequencial e retomável.
- Leitura calculada da relação entre retornos; o pesquisador confirma só o qualitativo.
- `projeto atualizar`: regenera, na ordem do grafo, as arestas de construção defasadas.
- `projeto cascata` atribui a reprovação só à aresta que ela nomeia.
- `projeto panorama --resumo` e `--falhas`.

**Fora de escopo:** execução por API e
pré-classificação assistida (descartadas pelo pesquisador); `projeto conferir` e `autoteste --bloco`; automação de
interface da WoS e da Scopus; ações `remedir` e `revisar` do grafo.

## Capabilities

### New Capabilities

- Nenhuma.

### Modified Capabilities

- `sondagens-por-base`: leitura calculada e registro em lote.
- `registro-das-execucoes`: importação por manifesto.
- `cascata-dos-artefatos`: atribuição da reprovação e `projeto atualizar`.
- `panorama-do-projeto`: `--resumo` e `--falhas`.
- `interface-de-comando`: `projeto atualizar` entre os subcomandos canônicos.

## Impact

`src/rsl/`, autoteste, `docs/procedimentos.md`, `docs/avaliacao.toml` e as skills
`sondar-base`, `executar-busca` e `revisar-projeto`.
