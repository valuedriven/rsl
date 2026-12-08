# Proposta

## Why

O `termos buscar --gravar` interrompe na falha de fonte externa, mas não deixa caminho para
concluir os termos restantes: a URL só aparece na mensagem, e a consulta manual fica sem
registro.

## What Changes

- Na falha, grava em `[dados] temporarios` um manifesto passivo com a requisição interrompida e
  as restantes (termo, faceta, idioma, instrumento, tarefa, URL), sem nova requisição; o
  cabeçalho nomeia a causa, as contagens e a restrição em 403, 429 ou captcha.
- O registro ganha `origem_da_consulta`: `"automática"` pelo script; `"manual"` pelo
  pesquisador, ao preencher o termo interrompido, com `consultado_em`; o termo fica congelado e
  a listagem mostra a origem.
- A leitura valida a origem e exige `consultado_em` quando ela existe; tabela anterior com
  `consultado_em` e sem origem é automática.
- Fora de escopo: `termos validar --gravar`, `versoes validar`, importação de JSON, abertura de
  navegador, mudança da regra de não repetir e restrição além do aviso.

## Capabilities

### Modified Capabilities

- `validacao-terminologica`: manifesto da consulta manual e origem da consulta no registro.

## Impact

`src/rsl/termos/` (validacao, registro e o novo manifesto), `src/rsl/autoteste/validacao.py`,
`config.toml`, a skill `estabelecer-controle-terminologico` e `README.md`.
