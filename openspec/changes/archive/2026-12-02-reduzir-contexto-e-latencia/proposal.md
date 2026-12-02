# Proposal

## Why

Cada passo de modelo carrega cerca de 160 mil tokens (98% de cache), cada mensagem gera
cerca de 36 passos, 2.380 passos passam de 200 mil tokens e 314 passam de 60 s; a medição
completa, com recorte e consulta repetível, está em
`../../medir-uso-depois-do-ajuste/medicao.md`. A revisão está em M3/E2, com
aderência de 5,26%. Reduzir custo e latência sem alterar o contrato dos scripts.

## What Changes

- Configurar o OpenCode por projeto: teto de contexto, limite de saída de ferramenta,
  timeout, compactação e perfis de equilíbrio, rapidez e economia.
- Higiene de sessão: uma sessão por etapa, handoff pelo `projeto panorama`, chamadas
  paralelas e leitura limitada.
- Delegar varredura ao subagente `explore`.
- Revisar skills e cenários de spec, podando só com evidência; criar índice de specs.
- Corrigir a referência a `data/sondagens.json` e limpar `tmp/`.

**Fora de escopo:** mudanças de comportamento da CLI (`projeto conferir`, `--resumo`,
`--falhas`, `autoteste --bloco`); exigem change próprio.

## Capabilities

### New Capabilities

- Nenhuma.

### Modified Capabilities

- Nenhuma; a mudança é de configuração, ferramenta e documentação. O `.openspec.yaml` declara
  `skip_specs: true`.

## Impact

`opencode.jsonc` (novo), `AGENTS.md`, `CLAUDE.md`, `.agents/skills/`, `openspec/specs/`,
`data/historico.md` e `tmp/`. Sem alteração em `src/rsl/` nem no protocolo.
