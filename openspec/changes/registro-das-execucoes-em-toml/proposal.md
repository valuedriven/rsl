# Proposta

## Why

O registro das execuções em JSON escapa as aspas das consultas (`\"`), justamente a parte que
se audita: a consulta registrada não se lê nem se compara com a da base sem desfazer o escape.

## What Changes

- **BREAKING** O registro das execuções passa a TOML (`registro_coleta.toml`), com o mesmo
  conteúdo e o mesmo esquema lógico; a consulta fica em string literal multilinha, sem escape.
- `[execucao] registro` apontando um `.json` reprova com CONFIGURACAO, nomeando o formato novo.
- Conversão por script da change, conferida pela igualdade das estruturas lidas.

## Capabilities

### Modified Capabilities

- `registro-das-execucoes`; e os requisitos de outras specs que citam o registro em JSON.

## Fora de escopo

- O protocolo de busca em TOML (change `decomposicao-do-protocolo`) e a conferência de caminho
  literal (change `caminho-literal-por-pasta`).
- O registro de consultas terminológicas, que já é TOML.
