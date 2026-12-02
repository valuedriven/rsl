# Spec Delta

## MODIFIED Requirements

### Requirement: Esquema fechado da base do registro
Cada base de `bases` do registro das execuções SHALL ter só `base` e `execucoes`. Chave
diferente delas MUST reprovar `dados conferir`, nomeando a base e a chave, sem regra própria
para cada chave alheia. O `id` de uma execução MUST NOT ter a forma de resultado de sondagem
que a gramática declara. O registro das execuções é de uso exclusivo do fluxo de execução:
os resultados de sondagem ficam no bloco de resultados do `sondagens.toml` da pasta da base.

#### Scenario: Resultado de sondagem no registro das execuções
- **WHEN** `data/consulta_bases.json` tem `bases.BD1.sondagens`
- **THEN** `dados conferir` reprova o registro, nomeando BD1 e a chave `sondagens`

#### Scenario: Chave alheia qualquer
- **WHEN** uma base do registro traz a chave `observacao`
- **THEN** `dados conferir` reprova o registro, nomeando a base e a chave

#### Scenario: Id de execução na forma de sondagem
- **WHEN** uma execução de BD2 tem `id = "sd1-2026-11-25"`
- **THEN** `dados conferir` reprova o registro, nomeando a execução e a forma reservada
