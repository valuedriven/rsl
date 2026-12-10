# Spec Delta

## MODIFIED Requirements

### Requirement: Registro das execuções em arquivo próprio
Cada execução SHALL ter uma tabela em `[[execucoes]]` do `execucoes.toml` da pasta da sua
base (`[execucao] buscas`). A entrada SHALL conter `id`, `identificador`, `expressao`,
`texto`, `filtros`, `data_hora`, `retorno`, `registros_lidos`, `colecao_zotero` e `estado`.
`estado` SHALL ser `ativa`, `vencido` ou `expurgada`. `colecao_zotero` SHALL ser não vazio,
salvo na execução com `registros_lidos` zero, em que SHALL ser vazio; na execução
`expurgada`, SHALL manter a chave que a coleção tinha antes do expurgo. A entrada MUST NOT
conter `forma`, `mede`, `origem`, caminho de arquivo nem observação em prosa. A base sem
execução registrada SHALL não ter `execucoes.toml`, e a ausência não reprova.

#### Scenario: Execução registrada
- **WHEN** `execucoes importar` conclui uma execução da WoS para a EB4
- **THEN** o `execucoes.toml` da pasta `wos` de `[execucao] buscas` traz a execução em
  `[[execucoes]]` com os campos exigidos, e `estado` igual a `ativa`

#### Scenario: Campo retirado
- **WHEN** a entrada de uma execução traz `origem` ou `arquivo`
- **THEN** `dados validar` reprova o registro, nomeando a base, a execução e o campo

#### Scenario: Campo obrigatório ausente
- **WHEN** a entrada de uma execução não traz `filtros`
- **THEN** `dados validar` reprova o registro, nomeando a base, a execução e o campo

#### Scenario: Estado ausente
- **WHEN** a entrada de uma execução não traz `estado`
- **THEN** `dados validar` reprova o registro, nomeando a base, a execução e o campo

#### Scenario: Estado fora dos valores
- **WHEN** a entrada de uma execução traz `estado` diferente de `ativa`, `vencido` e `expurgada`
- **THEN** `dados validar` reprova o registro, nomeando a base, a execução e o valor

#### Scenario: Coleção vazia em execução com registros
- **WHEN** a entrada de uma execução com `registros_lidos` maior que zero traz
  `colecao_zotero` vazio
- **THEN** `dados validar` reprova o registro, nomeando a base e a execução

#### Scenario: Coleção vazia em execução de retorno zero
- **WHEN** a entrada de uma execução com `registros_lidos` zero traz `colecao_zotero` vazio
- **THEN** `dados validar` não reprova essa entrada

#### Scenario: Coleção preservada na execução expurgada
- **WHEN** uma execução vencida é expurgada e a coleção dela é apagada
- **THEN** a entrada continua com `estado` igual a `expurgada` e com a chave antiga em
  `colecao_zotero`

### Requirement: Esquema fechado da base do registro
O `execucoes.toml` de uma base SHALL ter só `execucoes`. Chave diferente dela MUST reprovar
`dados validar`, nomeando a base e a chave, sem regra própria para cada chave alheia. O `id`
de uma execução MUST NOT ter a forma de resultado de sondagem que a gramática declara, e MUST
NOT repetir-se na mesma base. O registro das execuções é de uso exclusivo do fluxo de
execução: os resultados de sondagem ficam no bloco de resultados do `sondagens.toml` da pasta
da base.

#### Scenario: Resultado de sondagem no registro das execuções
- **WHEN** o `execucoes.toml` da pasta `wos` tem `sondagens`
- **THEN** `dados validar` reprova o registro, nomeando a WoS e a chave `sondagens`

#### Scenario: Chave alheia qualquer
- **WHEN** o registro de uma base traz a chave `observacao`
- **THEN** `dados validar` reprova o registro, nomeando a base e a chave

#### Scenario: Id de execução na forma de sondagem
- **WHEN** uma execução de BD2 tem `id = "sd1-2026-11-25"`
- **THEN** `dados validar` reprova o registro, nomeando a execução e a forma reservada

### Requirement: Consulta registrada sem escape
O `texto` de cada execução SHALL ser gravado de modo que a consulta apareça no arquivo
exatamente como foi submetida, sem escape de aspas, e a leitura SHALL devolver o mesmo texto,
caractere por caractere. A gravação SHALL reescrever só a entrada afetada, preservando o resto
do arquivo byte a byte. `[execucao] registro` na configuração MUST reprovar com
CONFIGURACAO, nomeando o `execucoes.toml` da pasta da base.

#### Scenario: Consulta com aspas
- **WHEN** `execucoes importar` registra uma consulta com `TS=(("ontologia" OR "ontologias"))`
- **THEN** a linha do arquivo traz `"ontologia"` sem barra invertida, e a leitura devolve o
  texto submetido

#### Scenario: Consulta com sequência de aspas simples triplas
- **WHEN** a consulta contém `'''`
- **THEN** a gravação usa a forma TOML que a preserva, e a leitura devolve o texto submetido

#### Scenario: Registro antigo
- **WHEN** o `config.toml` traz `[execucao] registro`
- **THEN** o subcomando sai com CONFIGURACAO, nomeando a chave e o `execucoes.toml` da pasta
  da base

## ADDED Requirements

### Requirement: Gravação só no registro da base afetada
`execucoes importar`, a deduplicação e o expurgo SHALL gravar só o `execucoes.toml` das bases
cujas execuções mudam, preservando byte a byte o das demais. A deduplicação que move a
duplicata de uma execução SHALL registrá-la no arquivo da base dessa execução.

#### Scenario: Importação numa base
- **WHEN** `execucoes importar` registra uma execução da Scopus
- **THEN** só o `execucoes.toml` da pasta `scopus` muda

#### Scenario: Duplicata entre bases
- **WHEN** a deduplicação move da coleção de uma execução da Scopus um item que já estava numa
  execução da WoS
- **THEN** a duplicata fica registrada na execução da Scopus, e o `execucoes.toml` da WoS não
  muda
