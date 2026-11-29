# Spec Delta

## MODIFIED Requirements

### Requirement: Registro das execuções em arquivo próprio
Cada execução SHALL ter uma entrada em `bases.BDn.execucoes[]` do arquivo de registro das
execuções, apontado por `[dados] registro`. A entrada SHALL conter `id`, `identificador`,
`expressao`, `texto`, `filtros`, `data_hora`, `retorno`, `registros_lidos` e
`colecao_zotero`. A entrada MUST NOT conter `forma`, `mede`, `origem`, caminho de arquivo
nem observação em prosa.

#### Scenario: Execução registrada
- **WHEN** `busca registrar` conclui uma execução da WoS para a EB4
- **THEN** `data/consulta_bases.json` traz a execução em `bases.BD1.execucoes[]` com os campos
  exigidos

#### Scenario: Campo retirado
- **WHEN** a entrada de uma execução traz `origem` ou `arquivo`
- **THEN** `dados conferir` reprova o registro, nomeando a base, a execução e o campo

#### Scenario: Campo obrigatório ausente
- **WHEN** a entrada de uma execução não traz `filtros`
- **THEN** `dados conferir` reprova o registro, nomeando a base, a execução e o campo

### Requirement: Esquema fechado da base do registro
Cada base de `bases` do registro das execuções SHALL ter só `base` e `execucoes`. Chave
diferente delas MUST reprovar `dados conferir`, nomeando a base e a chave, sem regra própria
para cada chave alheia. O `id` de uma execução MUST NOT ter a forma de resultado de sondagem
que a gramática declara. O registro das execuções é de uso exclusivo do fluxo de execução:
os resultados de sondagem ficam no arquivo de sondagens (`[dados] sondagens`).

#### Scenario: Resultado de sondagem no registro das execuções
- **WHEN** `data/consulta_bases.json` tem `bases.BD1.sondagens`
- **THEN** `dados conferir` reprova o registro, nomeando BD1 e a chave `sondagens`

#### Scenario: Chave alheia qualquer
- **WHEN** uma base do registro traz a chave `observacao`
- **THEN** `dados conferir` reprova o registro, nomeando a base e a chave

#### Scenario: Id de execução na forma de sondagem
- **WHEN** uma execução de BD2 tem `id = "sd1-2026-11-25"`
- **THEN** `dados conferir` reprova o registro, nomeando a execução e a forma reservada
