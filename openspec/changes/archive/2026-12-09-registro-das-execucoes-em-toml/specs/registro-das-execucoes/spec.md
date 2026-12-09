## MODIFIED Requirements

### Requirement: Registro das execuções em arquivo próprio
Cada execução SHALL ter uma tabela em `[[bases.BDn.execucoes]]` do arquivo TOML de registro das
execuções, apontado por `[execucao] registro`. A entrada SHALL conter `id`, `identificador`,
`expressao`, `texto`, `filtros`, `data_hora`, `retorno`, `registros_lidos`, `colecao_zotero` e
`estado`. `estado` SHALL ser `ativa`, `vencido` ou `expurgada`. `colecao_zotero` SHALL ser não
vazio, salvo na execução com `registros_lidos` zero, em que SHALL ser vazio; na execução
`expurgada`, SHALL manter a chave que a coleção tinha antes do expurgo. A entrada MUST NOT
conter `forma`, `mede`, `origem`, caminho de arquivo nem observação em prosa.

#### Scenario: Execução registrada
- **WHEN** `execucoes importar` conclui uma execução da WoS para a EB4
- **THEN** o arquivo de `[execucao] registro` traz a execução em `[[bases.BD1.execucoes]]` com
  os campos exigidos, e `estado` igual a `ativa`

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

## ADDED Requirements

### Requirement: Consulta registrada sem escape
O `texto` de cada execução SHALL ser gravado de modo que a consulta apareça no arquivo
exatamente como foi submetida, sem escape de aspas, e a leitura SHALL devolver o mesmo texto,
caractere por caractere. A gravação SHALL reescrever só a entrada afetada, preservando o resto
do arquivo byte a byte. Registro em JSON MUST reprovar com CONFIGURACAO, nomeando
`[execucao] registro` e o formato TOML.

#### Scenario: Consulta com aspas
- **WHEN** `execucoes importar` registra uma consulta com `TS=(("ontologia" OR "ontologias"))`
- **THEN** a linha do arquivo traz `"ontologia"` sem barra invertida, e a leitura devolve o
  texto submetido

#### Scenario: Consulta com sequência de aspas simples triplas
- **WHEN** a consulta contém `'''`
- **THEN** a gravação usa a forma TOML que a preserva, e a leitura devolve o texto submetido

#### Scenario: Registro antigo
- **WHEN** `[execucao] registro` aponta um arquivo `.json`
- **THEN** o subcomando sai com CONFIGURACAO, nomeando a chave e o formato TOML
