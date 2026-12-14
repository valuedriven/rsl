# Proposal

## Why

A revisão de 2026-12-14 achou números que não medem o que dizem: o panorama soma o retorno de
cada lote (28 123 identificados na WoS para uma consulta de 4 798) e de expressões fora do
corpus; um lote com retorno divergente passou em `buscas validar`; exportação ausente do cache
vira recuperação 0/15; a fidelidade diz "nenhuma execução direta" quando ela existe; o panorama
sem pendência imprime "presente".

## What Changes

- Identificados: `registros_lidos` das ativas da executada, igual em `corpus contar` e no panorama.
- `buscas validar` reprova lotes de uma consulta com retorno diferente ou soma que não fecha.
- Indicador sem exportação no cache sai sem valor e nomeia a que falta.
- O sem dado da fidelidade diz o motivo; a lista vazia de pendências o diz.

Fora de escopo: reexecutar a busca e refazer o cache; campo próprio de lote; limiares e rubrica.

## Capabilities

### New Capabilities

### Modified Capabilities
- `fluxograma-prisma`: identificados só da executada.
- `panorama-do-projeto`: identificados de `corpus contar` e lista vazia de pendências.
- `registro-das-execucoes`: coerência dos lotes de uma consulta.
- `relatorio-de-indicadores`: indicador sem exportação no cache.
- `avaliacao-do-projeto`: motivo do sem dado.

## Impact

`src/rsl/avaliacao/estado.py`, `src/rsl/auditoria_corpus/contagem.py`,
`src/rsl/avaliacao/comandos.py`, `src/rsl/avaliacao/registro.py`,
`src/rsl/busca/indicadores.py`, `src/rsl/coerencia.py`; autoteste.
