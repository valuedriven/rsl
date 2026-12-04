# Proposta

## Why

Uma consulta executada com retorno zero não se registra: `busca importar` exige exportação
com ao menos um registro. A consulta 4d da EB4 na ERIC, executada em 2026-12-03 e com o zero
confirmado na reexecução (PD48), fica fora do registro das execuções. O registro não mostra
que ela foi executada, e o relato PRISMA-S perde a linha dela.

## What Changes

- `busca importar` passa a aceitar `--retorno 0` sem ARQUIVO, individual e no manifesto, que
  passa a dispensar `arquivo` nessa entrada. A execução vazia se registra com texto, filtros,
  data e hora, `retorno` e `registros_lidos` zero, sem coleção no Zotero e sem cache.
- Sem ARQUIVO e com retorno diferente de zero, a recusa por USO se mantém. Com ARQUIVO, a
  regra continua a de hoje.
- `dados conferir` aceita `colecao_zotero` vazio só quando `registros_lidos` é zero.
- Derivação, contagens, conferências, indicadores, deduplicação e `busca obter` leem a
  execução vazia como zero registros, sem exigir cache.

## Fora de escopo

- O julgamento do zero. "EB4 = 0 ou EB5 = 0 é defeito até prova em contrário" continua
  sendo regra do procedimento, e o importador não a aplica.
- Exportação vazia em arquivo, que continua recusada.
- O registro da 4d em si, que é operação posterior à change.

## Capabilities

### New Capabilities

### Modified Capabilities
- `registro-das-execucoes`: a execução de retorno zero se registra sem coleção e sem cache, e
  o manifesto dispensa `arquivo` nela.

## Impact

Arquivos afetados:
- `src/rsl/busca/execucao.py`: argumentos, `prepara`, importação e `obter`;
- `src/rsl/busca/registro.py`: `exige_exportacao` e `coleta`;
- `src/rsl/busca/sensibilidade.py`, `src/rsl/busca/deduplicacao.py`, `src/rsl/dados.py`;
- autoteste;
- skill `executar-busca` e `docs/procedimentos.md`.

Toca os mesmos leitores que a change `recorte-temporal-local`.
