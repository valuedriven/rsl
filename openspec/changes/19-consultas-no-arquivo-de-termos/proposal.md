# Proposal

## Why

A decisão sobre o termo (`aceite_ReT`, `termo_adotado`) fica no arquivo de termos, e o que a
fundamenta (termos localizados, recomendação, data e origem da consulta), no registro de
consultas, em outra pasta. O pesquisador decide olhando dois arquivos, e o projeto mantém a
sincronia entre eles.

## What Changes

- **BREAKING** Os campos da consulta (`consultado_em`, `origem_da_consulta`,
  `termos_localizados`, `termo_recomendado`, `recomendacao`) passam à tabela do termo no
  arquivo de termos, antes dos campos do pesquisador.
- **BREAKING** Saem o registro de consultas, `[execucao] consultas` e `termo_informado`.
- O script altera só as linhas da consulta e insere `termo_adotado = ""` (todo termo
  consultado) e `aceite_ReT = ""` (quem aguarda aceite); o resto fica byte a byte.
- Migração única dos dados atuais.

Fora de escopo: regras de consulta, aceite e adoção.

## Capabilities

### New Capabilities

### Modified Capabilities
- `gestao-dos-termos`: arquivo de termos com os campos da consulta.
- `validacao-terminologica`: consulta na tabela do termo; sai o registro de consultas.
- `interface-de-comando`: sai `[execucao] consultas`.
- `gramatica-do-protocolo`: sai o grupo do registro de consultas.
- `gravacao-das-fontes`: um arquivo de termos, não dois.

## Impact

`src/rsl/termos/`, `contexto.py`, `dados.py`, `config.py`, `config.toml`, autoteste, README,
skill `estabelecer-controle-terminologico`, `docs/protocolo/termos.toml`;
`docs/execucao/consultas_terminologicas.toml` sai.
