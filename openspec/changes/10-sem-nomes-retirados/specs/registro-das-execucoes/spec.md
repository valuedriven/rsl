## ADDED Requirements

### Requirement: Registro das execuções em arquivo da base
Cada execução SHALL ter uma tabela em `[[execucoes]]` do `execucoes.toml` da pasta da sua
base (`[execucao] buscas`). A entrada SHALL conter `id`, `identificador`, `expressao`,
`texto`, `filtros`, `data_hora`, `retorno`, `registros_lidos`, `colecao_zotero`, `duplicatas_removidas`, `duplicatas` (lista) e `estado`, e, opcionais, `status` e
`justificativa_divergencia`.
`estado` SHALL ser `ativa`, `vencido` ou `expurgada`. `colecao_zotero` SHALL ser não vazio,
salvo na execução com `registros_lidos` zero, em que SHALL ser vazio; na execução
`expurgada`, SHALL manter a chave que a coleção tinha antes do expurgo. O conjunto de campos da entrada é fechado: campo fora dele MUST reprovar com DADOS, nomeando a base, a execução e o campo. A base sem
execução registrada SHALL não ter `execucoes.toml`, e a ausência não reprova.

#### Scenario: Execução registrada
- **WHEN** `buscas importar` conclui uma execução da WoS para a EB4
- **THEN** o `execucoes.toml` da pasta `wos` de `[execucao] buscas` traz a execução em
  `[[execucoes]]` com os campos exigidos, e `estado` igual a `ativa`

#### Scenario: Campo fora do conjunto
- **WHEN** a entrada de uma execução traz `campo_alheio`
- **THEN** `buscas validar` reprova o registro, nomeando a base, a execução e o campo

#### Scenario: Campo obrigatório ausente
- **WHEN** a entrada de uma execução não traz `filtros`
- **THEN** `buscas validar` reprova o registro, nomeando a base, a execução e o campo

#### Scenario: Lista de duplicatas ausente
- **WHEN** a entrada de uma execução não traz `duplicatas`
- **THEN** `buscas validar` reprova o registro, nomeando a base, a execução e o campo

#### Scenario: Estado ausente
- **WHEN** a entrada de uma execução não traz `estado`
- **THEN** `buscas validar` reprova o registro, nomeando a base, a execução e o campo

#### Scenario: Estado fora dos valores
- **WHEN** a entrada de uma execução traz `estado` diferente de `ativa`, `vencido` e `expurgada`
- **THEN** `buscas validar` reprova o registro, nomeando a base, a execução e o valor

#### Scenario: Coleção vazia em execução com registros
- **WHEN** a entrada de uma execução com `registros_lidos` maior que zero traz
  `colecao_zotero` vazio
- **THEN** `buscas validar` reprova o registro, nomeando a base e a execução

#### Scenario: Coleção vazia em execução de retorno zero
- **WHEN** a entrada de uma execução com `registros_lidos` zero traz `colecao_zotero` vazio
- **THEN** `buscas validar` não reprova essa entrada

#### Scenario: Coleção preservada na execução expurgada
- **WHEN** uma execução vencida é expurgada e a coleção dela é apagada
- **THEN** a entrada continua com `estado` igual a `expurgada` e com a chave antiga em
  `colecao_zotero`

### Requirement: Consulta registrada em forma literal
O `texto` de cada execução SHALL ser gravado de modo que a consulta apareça no arquivo
exatamente como foi submetida, sem escape de aspas, e a leitura SHALL devolver o mesmo texto,
caractere por caractere. A gravação SHALL reescrever só a entrada afetada, preservando o resto
do arquivo byte a byte.

#### Scenario: Consulta com aspas
- **WHEN** `buscas importar` registra uma consulta com `TS=(("ontologia" OR "ontologias"))`
- **THEN** a linha do arquivo traz `"ontologia"` sem barra invertida, e a leitura devolve o
  texto submetido

#### Scenario: Consulta com sequência de aspas simples triplas
- **WHEN** a consulta contém `'''`
- **THEN** a gravação usa a forma TOML que a preserva, e a leitura devolve o texto submetido

#### Scenario: Chave de [execucao] sem lugar no esquema
- **WHEN** o `config.toml` traz, em `[execucao]`, chave que o esquema não declara
- **THEN** o subcomando sai com CONFIGURACAO, nomeando a chave como desconhecida

## REMOVED Requirements

### Requirement: Registro das execuções em arquivo próprio
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Registro das execuções em arquivo da base», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Consulta registrada sem escape
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Consulta registrada em forma literal», com o texto vigente e as recusas como casos da recusa genérica.
