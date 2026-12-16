# Proposal

## Why

O dossiê de consistência de `projeto avaliar` só existe no terminal. O relato da revisão
precisa de um retrato dele, datado, na pasta das saídas geradas; a rubrica continua em
`[gestao] avaliacao`, que guarda só o que o pesquisador edita (decisão do pesquisador,
opção b, leitura ii).

## What Changes

- `projeto avaliar --gravar` grava em `[relato] avaliacao` (`docs/relato/avaliacao.md`) o
  retrato do dossiê detalhado, em Markdown, com a data e a hora da avaliação.
- O retrato é datado: não se confere contra o estado corrente, e nenhum subcomando lê valor
  dele. Regravar é rodar de novo com `--gravar`.
- Rubrica reprovada recusa a gravação. `--gravar` não se combina com `--json` nem com `--secao`.
- Sem `--gravar`, nada muda.

Fora de escopo: mover `avaliacao.toml`; conferir o retrato contra o estado (é retrato, não
saída reproduzível); histórico de retratos (o git guarda as versões); mudar a rubrica.

## Capabilities

### New Capabilities

### Modified Capabilities
- `avaliacao-do-projeto`: o dossiê pode ser gravado como retrato datado em `[relato] avaliacao`.

## Impact

`src/rsl/avaliacao/comandos.py` (`cmd_avaliar`, renderização em Markdown a partir dos mesmos
dados), `src/rsl/tabela_de_comandos.py`, `src/rsl/config.py`, `config.toml`, autoteste
(`avaliacao`), README, `guia/fluxo.md` (M4/E2). Independe das changes 31 a 33.
