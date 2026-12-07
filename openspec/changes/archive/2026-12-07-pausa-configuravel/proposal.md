# Proposta

## Why

A consulta aos instrumentos TemaTres sofre resets intermitentes no handshake TLS, e a pausa
entre requisições é hoje a constante `tematres.PAUSA` (1,0 s), que só se altera editando o
código. O pesquisador precisa desacelerar a consulta sem tocar na implementação.

## What Changes

- Nova chave `[termos] pausa` no `config.toml`: segundos entre requisições ao serviço
  TemaTres, número finito não negativo, com `1.0` no arquivo do projeto.
- Os comandos que consultam o TemaTres (`termos buscar`, `termos validar`, `termos sugerir`
  e `versoes validar`) passam a usar o valor da configuração; cliente injetado no autoteste
  continua com pausa zero.
- `configuracao mostrar` exibe a pausa em uso; `README.md` e a skill
  `estabelecer-controle-terminologico` documentam a chave.
- Fora de escopo: nova tentativa automática, pausa por instrumento, pausa dos clientes de
  metadados e do Zotero, opção de linha de comando, detecção automática de bloqueio e
  qualquer mudança da regra de parada em `FONTE_EXTERNA`.

## Capabilities

### Modified Capabilities

- `validacao-terminologica`: a pausa entre requisições ao TemaTres vem da configuração.

## Impact

`config.toml`, `src/rsl/config.py`, `src/rsl/termos/validacao.py`,
`src/rsl/termos/tematres.py`, `src/rsl/autoteste/configuracao.py`,
`src/rsl/autoteste/validacao.py`, `openspec/specs/validacao-terminologica/spec.md`,
`README.md` e a skill `estabelecer-controle-terminologico`.
