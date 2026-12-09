## MODIFIED Requirements

### Requirement: Registro das execuções em arquivo próprio
Cada execução SHALL ter uma entrada em `bases.BDn.execucoes[]` do arquivo de registro das
execuções, apontado por `[execucao] registro`. A entrada SHALL conter `id`, `identificador`,
`expressao`, `texto`, `filtros`, `data_hora`, `retorno`, `registros_lidos`, `colecao_zotero` e
`estado`. `estado` SHALL ser `ativa`, `vencido` ou `expurgada`. `colecao_zotero` SHALL ser não
vazio, salvo na execução com `registros_lidos` zero, em que SHALL ser vazio; na execução
`expurgada`, SHALL manter a chave que a coleção tinha antes do expurgo. A entrada MUST NOT
conter `forma`, `mede`, `origem`, caminho de arquivo nem observação em prosa.

#### Scenario: Execução registrada
- **WHEN** `execucoes importar` conclui uma execução da WoS para a EB4
- **THEN** o arquivo de `[execucao] registro` traz a execução em `bases.BD1.execucoes[]` com os campos
  exigidos, e `estado` igual a `ativa`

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
Cada base de `bases` do registro das execuções SHALL ter só `base` e `execucoes`. Chave
diferente delas MUST reprovar `dados validar`, nomeando a base e a chave, sem regra própria
para cada chave alheia. O `id` de uma execução MUST NOT ter a forma de resultado de sondagem
que a gramática declara. O registro das execuções é de uso exclusivo do fluxo de execução:
os resultados de sondagem ficam no bloco de resultados do `sondagens.toml` da pasta da base.

#### Scenario: Resultado de sondagem no registro das execuções
- **WHEN** o arquivo de `[execucao] registro` tem `bases.BD1.sondagens`
- **THEN** `dados validar` reprova o registro, nomeando BD1 e a chave `sondagens`

#### Scenario: Chave alheia qualquer
- **WHEN** uma base do registro traz a chave `observacao`
- **THEN** `dados validar` reprova o registro, nomeando a base e a chave

#### Scenario: Id de execução na forma de sondagem
- **WHEN** uma execução de BD2 tem `id = "sd1-2026-11-25"`
- **THEN** `dados validar` reprova o registro, nomeando a execução e a forma reservada

### Requirement: Exportação preservada no cache
`execucoes importar` SHALL importar a exportação para a coleção da execução. Em seguida, SHALL
gravar em `<[temporarios] execucoes>/<base>/<identificador>.ris`, de forma atômica e com o
marcador de atualização, a cópia baixada dessa coleção no Zotero. O arquivo exportado pela
base MUST NOT ser a fonte do cache. Depois do registro, apagá-lo não muda nenhum resultado.
O cache MUST ter `registros_lidos` registros. Se não tiver, a importação SHALL sair com DADOS
e nomear a execução.

#### Scenario: Cache gravado no registro
- **WHEN** uma execução é registrada com sucesso
- **THEN** o cache existe no caminho do identificador, com marcador, tem `registros_lidos`
  registros e traz os campos como estão nos itens da coleção no Zotero

#### Scenario: Cache ausente
- **WHEN** uma análise precisa de uma execução cujo cache não existe
- **THEN** a análise baixa a cópia do Zotero e roda normalmente

#### Scenario: Exportação da base apagada
- **WHEN** o arquivo exportado pela base é apagado depois do registro
- **THEN** `indicadores gerar` e `sensibilidade medir` dão o mesmo resultado de antes
