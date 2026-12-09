## ADDED Requirements

### Requirement: Versão ativa por base e expressão
Para cada par formado por uma base do registro e uma expressão, a versão ativa SHALL ser o
conjunto das execuções do par com o maior `data_hora`; empate no maior `data_hora` SHALL manter
todas as empatadas na mesma versão ativa. As execuções do par com `data_hora` menor SHALL ser
`vencido`, e as de `estado` `expurgada` MUST NOT concorrer à versão ativa. A execução de retorno
zero SHALL concorrer como as demais.

#### Scenario: Execução nova vence a anterior
- **WHEN** um par tem uma execução de 01/12 e outra de 04/12
- **THEN** a de 04/12 é a versão ativa, a de 01/12 fica `vencido`, e os leitores de análise leem
  só a de 04/12

#### Scenario: Empate no maior instante
- **WHEN** um par tem três execuções de 04/12 no mesmo `data_hora` e uma de 01/12
- **THEN** as três de 04/12 formam a versão ativa, e a de 01/12 fica `vencido`

#### Scenario: Retorno zero vence
- **WHEN** a execução de maior `data_hora` de um par tem retorno zero e não tem coleção
- **THEN** ela é a versão ativa, e a execução anterior fica `vencido`

#### Scenario: Expurgada não concorre
- **WHEN** um par tem uma execução `expurgada` e uma execução mais recente sem `estado`
- **THEN** a mais recente é a versão ativa, e a expurgada continua fora da leitura

### Requirement: Leitura pela versão ativa
A versão ativa SHALL ser calculada do registro, e não do campo `estado`; todo leitor de análise
MUST usar só a versão ativa de cada par. Se a execução de maior `data_hora` do par tiver status
inválido, o par MUST ficar sem versão ativa, a leitura de análise MUST reprovar com DADOS, e a
execução anterior MUST NOT ser reativada.

#### Scenario: Estado divergente não muda a leitura
- **WHEN** o registro marca `ativa` uma execução anterior e o cálculo aponta outra como ativa
- **THEN** os leitores de análise usam a execução apontada pelo cálculo

#### Scenario: Rodada mais recente inválida
- **WHEN** a execução de maior `data_hora` de um par tem status inválido
- **THEN** o par fica sem versão ativa, nenhuma execução do par é lida, e a leitura reprova com
  DADOS, sem reativar a execução anterior

## MODIFIED Requirements

### Requirement: Registro das execuções em arquivo próprio
Cada execução SHALL ter uma entrada em `bases.BDn.execucoes[]` do arquivo de registro das
execuções, apontado por `[dados] registro`. A entrada SHALL conter `id`, `identificador`,
`expressao`, `texto`, `filtros`, `data_hora`, `retorno`, `registros_lidos`, `colecao_zotero` e
`estado`. `estado` SHALL ser `ativa`, `vencido` ou `expurgada`. `colecao_zotero` SHALL ser não
vazio, salvo na execução com `registros_lidos` zero, em que SHALL ser vazio; na execução
`expurgada`, SHALL manter a chave que a coleção tinha antes do expurgo. A entrada MUST NOT
conter `forma`, `mede`, `origem`, caminho de arquivo nem observação em prosa.

#### Scenario: Execução registrada
- **WHEN** `execucoes importar` conclui uma execução da WoS para a EB4
- **THEN** `data/consulta_bases.json` traz a execução em `bases.BD1.execucoes[]` com os campos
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

## ADDED Requirements

### Requirement: Coerência entre a versão ativa e o estado gravado
`dados validar` SHALL calcular a versão ativa de cada par e conferir o `estado` gravado: as
execuções do grupo ativo MUST ser `ativa`; as anteriores MUST ser `vencido` ou `expurgada`; e
nenhuma execução `expurgada` MAY ser mais recente que o grupo ativo. Divergência MUST reprovar,
nomeando a base, a expressão, a execução e os dois valores.

#### Scenario: Estado atrasado
- **WHEN** o registro marca `vencido` uma execução que o cálculo põe na versão ativa
- **THEN** `dados validar` reprova, nomeando a execução, o estado gravado e o calculado

#### Scenario: Ativa gravada como vencida
- **WHEN** o registro marca `ativa` uma execução anterior ao grupo ativo
- **THEN** `dados validar` reprova, nomeando a execução e os dois valores

#### Scenario: Expurgada mais recente
- **WHEN** uma execução `expurgada` tem `data_hora` maior que o grupo ativo do par
- **THEN** `dados validar` reprova, nomeando a execução e o grupo ativo

#### Scenario: Estados coerentes
- **WHEN** o estado gravado coincide com a versão calculada em todos os pares
- **THEN** `dados validar` não reprova por estado
