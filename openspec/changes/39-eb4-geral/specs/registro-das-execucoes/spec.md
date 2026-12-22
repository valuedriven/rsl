## ADDED Requirements

### Requirement: Expressão registrada declarada no protocolo
A `expressao` de toda execução registrada, em qualquer `estado`, SHALL ser uma expressão
declarada na tabela de expressões do protocolo. Execução de expressão ausente do protocolo MUST
reprovar `buscas validar` com DADOS, nomeando a base, a execução e a expressão, e remetendo à
migração do registro. `buscas importar` MUST recusar com USO a expressão ausente do protocolo,
sem gravar.

#### Scenario: Execução de expressão retirada
- **WHEN** o `execucoes.toml` da WoS tem uma execução cuja `expressao` o protocolo não declara
- **THEN** `buscas validar` reprova com DADOS, nomeando a WoS, a execução e a expressão

#### Scenario: Importação de expressão ausente
- **WHEN** se executa `buscas importar` na WoS com uma expressão que o protocolo não declara
- **THEN** o comando sai com USO, nomeando as expressões do protocolo, e nada é gravado

#### Scenario: Registro migrado
- **WHEN** toda execução registrada nomeia uma expressão declarada no protocolo
- **THEN** `buscas validar` não reprova por expressão

## MODIFIED Requirements

### Requirement: Importação recusada com STR defasada
`buscas importar`, individual e por manifesto, SHALL conferir, antes do Zotero, se cada STR do
protocolo é a gerada do quadro terminológico da sua faceta. Divergência MUST recusar a execução
com REPROVADO, MUST NOT acessar o Zotero e MUST NOT gravar o registro das execuções nem o cache;
a recusa MUST nomear cada divergência e o comando que a corrige. A STR defasada bloqueia todas as
bases; não há dispensa.

#### Scenario: STR defasada
- **WHEN** a STR3 do protocolo traz um termo que não consta do quadro da FCT3 e se executa
  `buscas importar --base wos --expressao <id da geral> --arquivo exportacao.ris --retorno 183`
- **THEN** a saída nomeia a STR3 e a correção por `termos validar --gravar`, termina com
  REPROVADO, o Zotero não é acessado, e o registro das execuções não muda

### Requirement: Importação por manifesto
`buscas importar --lote <manifesto>` SHALL importar as execuções declaradas no manifesto, um
arquivo TOML com uma tabela `[[execucoes]]` por exportação, com `base`, `expressao`,
`retorno`, `data_hora` e `filtros` obrigatórios, `arquivo` obrigatório salvo na entrada de
retorno zero, em que é dispensado, e `texto` e `justificar` opcionais, com o mesmo sentido das
opções da importação individual. O comando SHALL:
- conferir, antes de qualquer acesso ao Zotero, todas as entradas pelas regras da importação
  individual que não dependem do Zotero; havendo recusa, MUST NOT importar nenhuma, MUST
  listar todas as recusas e MUST terminar com o código mais grave entre elas;
- importar as entradas uma por vez, na ordem do manifesto, sem requisição em paralelo;
- registrar a entrada de retorno zero sem arquivo sem acessar o Zotero;
- pular, listando-a, a entrada cujo identificador calculado já está no registro das
  execuções, de modo que repetir o manifesto retoma de onde parou;
- parar na primeira falha de fonte externa, sem nova tentativa, com FONTE_EXTERNA, mantendo
  registradas as entradas já importadas e listando as que faltam.
`--lote` com argumento posicional ou opção da importação individual MUST sair com USO.

#### Scenario: Manifesto aceito
- **WHEN** o manifesto declara as quatro exportações da WoS de uma rodada, todas válidas
- **THEN** as quatro são importadas em sequência, cada uma na sua coleção, e o registro das
  execuções ganha quatro entradas

#### Scenario: Recusa antes do Zotero
- **WHEN** a terceira entrada aponta arquivo inexistente
- **THEN** nenhuma entrada é importada, o Zotero não é acessado, e a saída lista a recusa e
  termina com DADOS

#### Scenario: Retomada após falha externa
- **WHEN** o Zotero falha na terceira entrada e o manifesto é executado de novo depois
- **THEN** a primeira execução termina com FONTE_EXTERNA, com duas entradas registradas; a
  segunda pula as duas, listando-as, e importa as restantes

#### Scenario: Lote com argumento individual
- **WHEN** se executa `buscas importar --lote manifesto.toml --base wos --expressao <id da geral> --arquivo arquivo.ris`
- **THEN** a saída tem o código USO, e nada é importado

#### Scenario: Entrada de retorno zero no manifesto
- **WHEN** o manifesto traz uma entrada com `retorno = 0` e sem `arquivo`, ao lado de entradas
  com arquivo
- **THEN** a entrada de retorno zero é registrada sem coleção, e as demais são importadas como
  de costume

#### Scenario: Entrada sem arquivo e retorno positivo
- **WHEN** uma entrada do manifesto traz `retorno = 12` e não traz `arquivo`
- **THEN** nenhuma entrada é importada, a saída lista a recusa, e o código é USO

### Requirement: Execução de retorno zero
`buscas importar` SHALL registrar sem ARQUIVO a execução de retorno declarado zero, com
`retorno` e `registros_lidos` zero e `colecao_zotero` vazio, sem acessar o Zotero e sem
gravar cache. As regras que não dependem do arquivo SHALL valer como na importação com
arquivo. Sem ARQUIVO e com retorno diferente de zero, MUST sair com USO; com ARQUIVO, valem as
regras da importação com arquivo.

#### Scenario: Consulta sem resultados registrada
- **WHEN** se executa `buscas importar --base eric --expressao <id da geral> --retorno 0 --filtro ano=… --texto "…"`
- **THEN** a saída é OK, o registro das execuções ganha a entrada com `retorno` e
  `registros_lidos` zero e `colecao_zotero` vazio, e o Zotero não é acessado

#### Scenario: Sem arquivo e retorno positivo
- **WHEN** se executa `buscas importar --base eric --expressao <id da geral> --retorno 12 --filtro ano=…` sem ARQUIVO
- **THEN** a saída tem o código USO, e o registro das execuções não muda

#### Scenario: Arquivo vazio continua recusado
- **WHEN** se executa `buscas importar --base eric --expressao <id da geral> --arquivo vazio.ris --retorno 0 --filtro ano=…` com um
  arquivo sem registro legível
- **THEN** a saída tem o código DADOS, e nada é registrado

### Requirement: Identificador da execução de retorno zero
O identificador da execução de retorno zero SHALL distinguir execuções da mesma expressão, na
mesma base e na mesma data e hora, que tenham textos submetidos diferentes. O identificador
das execuções com registros MUST NOT mudar.

#### Scenario: Duas consultas vazias da mesma expressão
- **WHEN** duas consultas da geral com textos diferentes são registradas com retorno zero e a
  mesma data e hora
- **THEN** cada uma recebe identificador próprio, e as duas ficam registradas

### Requirement: Leitura da execução de retorno zero
As análises que leem as execuções SHALL ler a execução de retorno zero como zero registros,
sem exigir cache e sem sair com DADOS por cache ausente. `buscas obter` sobre ela SHALL sair
com OK, informando que a execução não tem exportação, sem acessar o Zotero.

#### Scenario: Derivação com execução vazia
- **WHEN** `expressoes contar` roda com uma execução da geral de retorno zero registrada, sem cache
- **THEN** a saída não é DADOS, e as contagens listam a execução com zero registros

#### Scenario: Reobtenção de execução vazia
- **WHEN** se executa `buscas obter` para uma execução de retorno zero
- **THEN** a saída é OK, informa que não há exportação, e o Zotero não é acessado

### Requirement: Lotes de uma consulta coerentes
As execuções ativas da mesma base, da mesma expressão e com o mesmo texto de consulta são
lotes da exportação de uma só consulta. `buscas validar` SHALL reprovar, com DADOS e nomeando
as execuções, o grupo de lotes em que o retorno declarado não é o mesmo em todos ou em que a
soma de `registros_lidos` difere do retorno. Execução única no grupo MUST NOT ser reprovada por
esta regra. Consultas diferentes de uma expressão particionada são grupos distintos.

#### Scenario: Retorno divergente entre lotes
- **WHEN** uma expressão da WoS tem seis lotes ativos com o mesmo texto, um com retorno 3 848 e 50
  registros lidos e cinco com retorno 4 798 e registros lidos que somam 4 798
- **THEN** `buscas validar` reprova com DADOS, nomeia o grupo e as execuções, e diz que os
  registros lidos somam 4 848 para o retorno de 4 798

#### Scenario: Lotes coerentes
- **WHEN** os oito lotes ativos de uma consulta da ERIC têm retorno 1 515 e registros lidos
  que somam 1 515
- **THEN** `buscas validar` não reprova o grupo

#### Scenario: Expressão particionada
- **WHEN** a geral da ERIC tem quatro execuções ativas, particionada, com textos diferentes e retornos 67, 10,
  7 e 0
- **THEN** cada execução é um grupo próprio, e nenhuma é reprovada por esta regra

#### Scenario: Autoteste dos lotes
- **WHEN** o autoteste injeta um lote com retorno diferente dos demais da mesma consulta
- **THEN** o caso reprova com DADOS; com a conferência desligada, o caso falha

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
- **WHEN** `buscas importar` conclui uma execução da WoS para a geral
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
