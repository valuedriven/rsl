# registro-das-execucoes Specification

## Purpose

Registrar cada execução de busca com o mínimo que o PRISMA-S exige e com o vínculo à coleção
do Zotero que guarda os registros recuperados, para que a execução seja rastreável e
reproduzível.

## Requirements

### Requirement: Registro das execuções em arquivo próprio
Cada execução SHALL ter uma entrada em `bases.BDn.execucoes[]` do arquivo de registro das
execuções, apontado por `[dados] registro`. A entrada SHALL conter `id`, `identificador`,
`expressao`, `texto`, `filtros`, `data_hora`, `retorno`, `registros_lidos` e
`colecao_zotero`. `colecao_zotero` SHALL ser não vazio, salvo na execução com
`registros_lidos` zero, em que SHALL ser vazio. A entrada MUST NOT conter `forma`, `mede`,
`origem`, caminho de arquivo nem observação em prosa.

#### Scenario: Execução registrada
- **WHEN** `execucoes importar` conclui uma execução da WoS para a EB4
- **THEN** `data/consulta_bases.json` traz a execução em `bases.BD1.execucoes[]` com os campos
  exigidos

#### Scenario: Campo retirado
- **WHEN** a entrada de uma execução traz `origem` ou `arquivo`
- **THEN** `dados validar` reprova o registro, nomeando a base, a execução e o campo

#### Scenario: Campo obrigatório ausente
- **WHEN** a entrada de uma execução não traz `filtros`
- **THEN** `dados validar` reprova o registro, nomeando a base, a execução e o campo

#### Scenario: Coleção vazia em execução com registros
- **WHEN** a entrada de uma execução com `registros_lidos` maior que zero traz
  `colecao_zotero` vazio
- **THEN** `dados validar` reprova o registro, nomeando a base e a execução

#### Scenario: Coleção vazia em execução de retorno zero
- **WHEN** a entrada de uma execução com `registros_lidos` zero traz `colecao_zotero` vazio
- **THEN** `dados validar` não reprova essa entrada

### Requirement: Esquema fechado da base do registro
Cada base de `bases` do registro das execuções SHALL ter só `base` e `execucoes`. Chave
diferente delas MUST reprovar `dados validar`, nomeando a base e a chave, sem regra própria
para cada chave alheia. O `id` de uma execução MUST NOT ter a forma de resultado de sondagem
que a gramática declara. O registro das execuções é de uso exclusivo do fluxo de execução:
os resultados de sondagem ficam no bloco de resultados do `sondagens.toml` da pasta da base.

#### Scenario: Resultado de sondagem no registro das execuções
- **WHEN** `data/consulta_bases.json` tem `bases.BD1.sondagens`
- **THEN** `dados validar` reprova o registro, nomeando BD1 e a chave `sondagens`

#### Scenario: Chave alheia qualquer
- **WHEN** uma base do registro traz a chave `observacao`
- **THEN** `dados validar` reprova o registro, nomeando a base e a chave

#### Scenario: Id de execução na forma de sondagem
- **WHEN** uma execução de BD2 tem `id = "sd1-2026-11-25"`
- **THEN** `dados validar` reprova o registro, nomeando a execução e a forma reservada

### Requirement: Mínimo do PRISMA-S
O conjunto das execuções SHALL permitir relatar, para cada uma, a base e a plataforma, a data
da execução, o texto completo da consulta, os filtros aplicados — ainda que nenhum — e o
número de resultados exibido pela base. A falta de qualquer desses dados MUST ser tratada
como defeito do registro, e não suprida por memória ou por outro documento. `execucoes importar`
SHALL exigir `--filtro CAMPO=VALOR` ou `--sem-filtro`; sem nenhum dos dois, sai com USO e nada
é registrado. `--sem-filtro` junto de `--filtro` também sai com USO. Com `--sem-filtro`, a
entrada grava `filtros` vazio, e `dados validar` o aceita como declaração de execução sem
filtro.

#### Scenario: Relato a partir do registro
- **WHEN** o relatório precisa da string completa e dos filtros de uma execução
- **THEN** os dois valores são lidos da entrada da execução, sem reconstituição

#### Scenario: Sem filtro declarado
- **WHEN** `execucoes importar` é executado sem nenhum `--filtro` e sem `--sem-filtro`
- **THEN** o subcomando sai com USO e nenhuma execução é registrada

#### Scenario: Execução sem filtro
- **WHEN** `execucoes importar` registra uma execução da ERIC com `--sem-filtro`
- **THEN** a entrada traz `filtros` vazio, e `dados validar` não a reprova por isso

#### Scenario: Filtros em forma estruturada
- **WHEN** a execução aplica recorte de ano, idioma e tipo documental
- **THEN** a entrada traz `filtros` com uma chave e um valor para cada dimensão aplicada

### Requirement: Identificador calculado e coleção vinculada
O `identificador` SHALL ser calculado pela função determinística que combina a sigla da base,
o identificador da expressão, a data e hora e as chaves de deduplicação dos registros, sem
depender da ordem destes. O nome da coleção da execução SHALL começar pelo identificador, e
a entrada SHALL guardar em `colecao_zotero` a chave da coleção. Duas execuções com o mesmo
identificador MUST ser recusadas com DADOS, sem escolha silenciosa.

#### Scenario: Mesma execução, mesmo identificador
- **WHEN** a mesma exportação é registrada com a mesma data e hora
- **THEN** o identificador calculado é o mesmo

#### Scenario: Execução repetida noutro dia
- **WHEN** a mesma exportação é registrada com outra data e hora
- **THEN** o identificador é diferente, e a coleção anterior não é reutilizada

#### Scenario: Identificador repetido
- **WHEN** já existe uma coleção cujo nome começa pelo identificador calculado
- **THEN** `execucoes importar` sai com DADOS, nomeando a coleção existente, e não cria outra

### Requirement: Importação automática na coleção da execução
`execucoes importar` SHALL importar a exportação para uma coleção nova, criada dentro da coleção
da base em `[zotero] search_collection`, pela via de `[zotero] acesso`. Antes de gravar o
registro, o subcomando SHALL conferir que a coleção tem exatamente `registros_lidos` itens.
Falha na importação MUST interromper sem gravar a execução e sem repetir o pedido recusado.

#### Scenario: Importação concluída
- **WHEN** a importação termina e a coleção tem o mesmo número de registros do arquivo
- **THEN** o registro da execução é gravado com a chave da coleção e o identificador

#### Scenario: Importação parcial
- **WHEN** a coleção fica com menos itens que `registros_lidos`
- **THEN** `execucoes importar` sai com FONTE_EXTERNA, informa a coleção criada e não grava a
  execução

#### Scenario: Retomada sem duplicar
- **WHEN** `execucoes importar` é repetido para uma execução cuja coleção já existe com o mesmo
  identificador e os mesmos registros
- **THEN** a coleção existente é verificada e nenhum item é importado de novo

#### Scenario: Via recusada
- **WHEN** a via configurada recusa a criação de item
- **THEN** `execucoes importar` sai com FONTE_EXTERNA, não troca de via e não grava a execução

### Requirement: Importação recusada com STR defasada
`execucoes importar`, individual e por manifesto, SHALL conferir, antes do Zotero, se cada STR do
protocolo é a gerada do quadro terminológico da sua faceta. Divergência MUST recusar a execução
com REPROVADO, MUST NOT acessar o Zotero e MUST NOT gravar o registro das execuções nem o cache;
a recusa MUST nomear cada divergência e o comando que a corrige. A STR defasada bloqueia todas as
bases; não há dispensa.

#### Scenario: STR defasada
- **WHEN** a STR3 do protocolo traz um termo que não consta do quadro da FCT3 e se executa
  `execucoes importar wos EB4 exportacao.ris --retorno 183`
- **THEN** a saída nomeia a STR3 e a correção por `termos validar --gravar`, termina com
  REPROVADO, o Zotero não é acessado, e o registro das execuções não muda

### Requirement: Importação recusada com procedimento defasado
`execucoes importar`, individual e por manifesto, SHALL conferir, antes do Zotero, se o procedimento
gravado da base da execução é igual à geração a partir da sua fonte. Divergência MUST recusar a
execução com REPROVADO, MUST NOT acessar o Zotero e MUST NOT gravar o registro das execuções nem
o cache; a recusa MUST nomear a divergência e o comando que a corrige. O procedimento defasado
bloqueia só a sua base; não há dispensa.

#### Scenario: Procedimento da base defasado
- **WHEN** o procedimento gravado da Scopus difere da geração e se importa uma execução da
  Scopus
- **THEN** a saída nomeia a Scopus e a correção por `busca gerar scopus --gravar` e termina com
  REPROVADO, sem gravar

#### Scenario: Procedimento de outra base defasado
- **WHEN** só o procedimento da Scopus difere da geração e se importa uma execução da WoS com
  STRs e procedimento da WoS iguais à geração
- **THEN** a importação da WoS segue

#### Scenario: Lote com base defasada
- **WHEN** o manifesto tem entradas da WoS e da Scopus e só o procedimento da Scopus está
  defasado
- **THEN** nenhuma entrada é importada, o Zotero não é acessado, e a saída lista a recusa da
  entrada da Scopus e termina com REPROVADO

### Requirement: Exportação preservada no cache
`execucoes importar` SHALL importar a exportação para a coleção da execução. Em seguida, SHALL
gravar em `<[dados] execucoes>/<base>/<identificador>.ris`, de forma atômica e com o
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

### Requirement: Reobtenção da exportação
O download da cópia de uma execução SHALL ler a coleção da execução em RIS, pela via
configurada, e recompô-la com os itens que a deduplicação moveu, buscados pela chave
registrada em `duplicatas`. A cópia MUST ter `registros_lidos` registros. Item movido ausente
da biblioteca, ou contagem diferente, MUST sair com DADOS, sem sobrescrever o cache anterior
e sem calcular. `execucoes obter` faz esse download sob pedido, sempre, como `--force` de uma
execução.

#### Scenario: Reobtenção antes da deduplicação
- **WHEN** a coleção ainda tem todos os registros e `duplicatas_removidas` é zero
- **THEN** a cópia baixada tem `registros_lidos` registros

#### Scenario: Reobtenção depois da deduplicação
- **WHEN** a deduplicação moveu itens para a coleção de duplicatas
- **THEN** a cópia baixada reúne os itens da execução e os movidos e tem `registros_lidos`
  registros

#### Scenario: Item movido ausente
- **WHEN** um item registrado em `duplicatas` não existe mais na biblioteca
- **THEN** o download sai com DADOS, nomeia o item e não sobrescreve o cache

### Requirement: Contagem anterior à deduplicação
`registros_lidos` SHALL ser o número de registros da exportação no momento do registro, e
MUST NOT ser alterado pela deduplicação. O número de duplicatas removidas SHALL ser gravado
em campo próprio da execução.

#### Scenario: Deduplicação posterior
- **WHEN** uma execução tinha 49 registros e 3 foram movidos para a coleção de duplicatas
- **THEN** `registros_lidos` continua 49 e `duplicatas_removidas` passa a 3

### Requirement: Importação por manifesto
`execucoes importar --lote <manifesto>` SHALL importar as execuções declaradas no manifesto, um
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
- **WHEN** se executa `execucoes importar --lote manifesto.toml wos EB4 arquivo.ris`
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
`execucoes importar` SHALL registrar sem ARQUIVO a execução de retorno declarado zero, com
`retorno` e `registros_lidos` zero e `colecao_zotero` vazio, sem acessar o Zotero e sem
gravar cache. As regras que não dependem do arquivo SHALL valer como na importação com
arquivo. Sem ARQUIVO e com retorno diferente de zero, MUST sair com USO; com ARQUIVO, valem as
regras da importação com arquivo.

#### Scenario: Consulta sem resultados registrada
- **WHEN** se executa `execucoes importar eric EB4 --retorno 0 --filtro ano=… --texto "…"`
- **THEN** a saída é OK, o registro das execuções ganha a entrada com `retorno` e
  `registros_lidos` zero e `colecao_zotero` vazio, e o Zotero não é acessado

#### Scenario: Sem arquivo e retorno positivo
- **WHEN** se executa `execucoes importar eric EB4 --retorno 12 --filtro ano=…` sem ARQUIVO
- **THEN** a saída tem o código USO, e o registro das execuções não muda

#### Scenario: Arquivo vazio continua recusado
- **WHEN** se executa `execucoes importar eric EB4 vazio.ris --retorno 0 --filtro ano=…` com um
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
sem exigir cache e sem sair com DADOS por cache ausente. `execucoes obter` sobre ela SHALL sair
com OK, informando que a execução não tem exportação, sem acessar o Zotero.

#### Scenario: Derivação com execução vazia
- **WHEN** `expressoes derivar` roda com uma execução da EB4 de retorno zero registrada, sem cache
- **THEN** a saída não é DADOS, e as contagens listam a execução com zero registros

#### Scenario: Reobtenção de execução vazia
- **WHEN** se executa `execucoes obter` para uma execução de retorno zero
- **THEN** a saída é OK, informa que não há exportação, e o Zotero não é acessado
