## ADDED Requirements

### Requirement: Execução de retorno zero
`busca importar` SHALL registrar sem ARQUIVO a execução de retorno declarado zero, com
`retorno` e `registros_lidos` zero e `colecao_zotero` vazio, sem acessar o Zotero e sem
gravar cache. As regras que não dependem do arquivo SHALL valer como na importação com
arquivo. Sem ARQUIVO e com retorno diferente de zero, MUST sair com USO; com ARQUIVO, valem as
regras da importação com arquivo.

#### Scenario: Consulta sem resultados registrada
- **WHEN** se executa `busca importar eric EB4 --retorno 0 --filtro ano=… --texto "…"`
- **THEN** a saída é OK, o registro das execuções ganha a entrada com `retorno` e
  `registros_lidos` zero e `colecao_zotero` vazio, e o Zotero não é acessado

#### Scenario: Sem arquivo e retorno positivo
- **WHEN** se executa `busca importar eric EB4 --retorno 12 --filtro ano=…` sem ARQUIVO
- **THEN** a saída tem o código USO, e o registro das execuções não muda

#### Scenario: Arquivo vazio continua recusado
- **WHEN** se executa `busca importar eric EB4 vazio.ris --retorno 0 --filtro ano=…` com um
  arquivo sem registro legível
- **THEN** a saída tem o código DADOS, e nada é registrado

### Requirement: Identificador da execução de retorno zero
O identificador da execução de retorno zero SHALL distinguir execuções da mesma expressão, na
mesma base e na mesma data e hora, que tenham textos submetidos diferentes. O identificador
das execuções com registros MUST NOT mudar.

#### Scenario: Duas consultas vazias da mesma expressão
- **WHEN** duas consultas da EB4 com textos diferentes são registradas com retorno zero e a
  mesma data e hora
- **THEN** cada uma recebe identificador próprio, e as duas ficam registradas

### Requirement: Leitura da execução de retorno zero
As análises que leem as execuções SHALL ler a execução de retorno zero como zero registros,
sem exigir cache e sem sair com DADOS por cache ausente. `busca obter` sobre ela SHALL sair
com OK, informando que a execução não tem exportação, sem acessar o Zotero.

#### Scenario: Derivação com execução vazia
- **WHEN** `busca derivar` roda com uma execução da EB4 de retorno zero registrada, sem cache
- **THEN** a saída não é DADOS, e as contagens listam a execução com zero registros

#### Scenario: Reobtenção de execução vazia
- **WHEN** se executa `busca obter` para uma execução de retorno zero
- **THEN** a saída é OK, informa que não há exportação, e o Zotero não é acessado

## MODIFIED Requirements

### Requirement: Registro das execuções em arquivo próprio
Cada execução SHALL ter uma entrada em `bases.BDn.execucoes[]` do arquivo de registro das
execuções, apontado por `[dados] registro`. A entrada SHALL conter `id`, `identificador`,
`expressao`, `texto`, `filtros`, `data_hora`, `retorno`, `registros_lidos` e
`colecao_zotero`. `colecao_zotero` SHALL ser não vazio, salvo na execução com
`registros_lidos` zero, em que SHALL ser vazio. A entrada MUST NOT conter `forma`, `mede`,
`origem`, caminho de arquivo nem observação em prosa.

#### Scenario: Execução registrada
- **WHEN** `busca importar` conclui uma execução da WoS para a EB4
- **THEN** `data/consulta_bases.json` traz a execução em `bases.BD1.execucoes[]` com os campos
  exigidos

#### Scenario: Campo retirado
- **WHEN** a entrada de uma execução traz `origem` ou `arquivo`
- **THEN** `dados conferir` reprova o registro, nomeando a base, a execução e o campo

#### Scenario: Campo obrigatório ausente
- **WHEN** a entrada de uma execução não traz `filtros`
- **THEN** `dados conferir` reprova o registro, nomeando a base, a execução e o campo

#### Scenario: Coleção vazia em execução com registros
- **WHEN** a entrada de uma execução com `registros_lidos` maior que zero traz
  `colecao_zotero` vazio
- **THEN** `dados conferir` reprova o registro, nomeando a base e a execução

#### Scenario: Coleção vazia em execução de retorno zero
- **WHEN** a entrada de uma execução com `registros_lidos` zero traz `colecao_zotero` vazio
- **THEN** `dados conferir` não reprova essa entrada

### Requirement: Importação por manifesto
`busca importar --lote <manifesto>` SHALL importar as execuções declaradas no manifesto, um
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
- **WHEN** se executa `busca importar --lote manifesto.toml wos EB4 arquivo.ris`
- **THEN** a saída tem o código USO, e nada é importado

#### Scenario: Entrada de retorno zero no manifesto
- **WHEN** o manifesto traz uma entrada com `retorno = 0` e sem `arquivo`, ao lado de entradas
  com arquivo
- **THEN** a entrada de retorno zero é registrada sem coleção, e as demais são importadas como
  de costume

#### Scenario: Entrada sem arquivo e retorno positivo
- **WHEN** uma entrada do manifesto traz `retorno = 12` e não traz `arquivo`
- **THEN** nenhuma entrada é importada, a saída lista a recusa, e o código é USO
