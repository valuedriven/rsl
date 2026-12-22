# registro-das-execucoes Specification

## Purpose

Registrar cada execução de busca com o mínimo que o PRISMA-S exige e com o vínculo à coleção
do Zotero que guarda os registros recuperados, para que a execução seja rastreável e
reproduzível.

## Requirements

### Requirement: Esquema fechado da base do registro
O `execucoes.toml` de uma base SHALL ter só `execucoes`. Chave diferente dela MUST reprovar
`buscas validar`, nomeando a base e a chave, sem regra própria para cada chave alheia. O `id`
de uma execução MUST NOT ter a forma de resultado de sondagem que a gramática declara, e MUST
NOT repetir-se na mesma base. O registro das execuções é de uso exclusivo do fluxo de
execução: os resultados de sondagem ficam no bloco de resultados do `sondagens.toml` da pasta
da base.

#### Scenario: Resultado de sondagem no registro das execuções
- **WHEN** o `execucoes.toml` da pasta `wos` tem `sondagens`
- **THEN** `buscas validar` reprova o registro, nomeando a WoS e a chave `sondagens`

#### Scenario: Chave alheia qualquer
- **WHEN** o registro de uma base traz a chave `observacao`
- **THEN** `buscas validar` reprova o registro, nomeando a base e a chave

#### Scenario: Id de execução na forma de sondagem
- **WHEN** uma execução de `BDn` tem `id = "sndn-2026-11-25"`
- **THEN** `buscas validar` reprova o registro, nomeando a execução e a forma reservada

### Requirement: Mínimo do PRISMA-S
O conjunto das execuções SHALL permitir relatar, para cada uma, a base e a plataforma, a data
da execução, o texto completo da consulta, os filtros aplicados — ainda que nenhum — e o
número de resultados exibido pela base. A falta de qualquer desses dados MUST ser tratada
como defeito do registro, e não suprida por memória ou por outro documento. `buscas importar`
SHALL exigir `--filtro CAMPO=VALOR` ou `--sem-filtro`; sem nenhum dos dois, sai com USO e nada
é registrado. `--sem-filtro` junto de `--filtro` também sai com USO. Com `--sem-filtro`, a
entrada grava `filtros` vazio, e `buscas validar` o aceita como declaração de execução sem
filtro.

#### Scenario: Relato a partir do registro
- **WHEN** o relatório precisa da string completa e dos filtros de uma execução
- **THEN** os dois valores são lidos da entrada da execução, sem reconstituição

#### Scenario: Sem filtro declarado
- **WHEN** `buscas importar` é executado sem nenhum `--filtro` e sem `--sem-filtro`
- **THEN** o subcomando sai com USO e nenhuma execução é registrada

#### Scenario: Execução sem filtro
- **WHEN** `buscas importar` registra uma execução da ERIC com `--sem-filtro`
- **THEN** a entrada traz `filtros` vazio, e `buscas validar` não a reprova por isso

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
- **THEN** `buscas importar` sai com DADOS, nomeando a coleção existente, e não cria outra

### Requirement: Importação automática na coleção da execução
`buscas importar` SHALL importar a exportação para uma coleção nova, criada dentro da coleção
da base em `[zotero] search_collection`, pela via de `[zotero] acesso`. Antes de gravar o
registro, o subcomando SHALL conferir que a coleção tem exatamente `registros_lidos` itens.
Falha na importação MUST interromper sem gravar a execução e sem repetir o pedido recusado.

#### Scenario: Importação concluída
- **WHEN** a importação termina e a coleção tem o mesmo número de registros do arquivo
- **THEN** o registro da execução é gravado com a chave da coleção e o identificador

#### Scenario: Importação parcial
- **WHEN** a coleção fica com menos itens que `registros_lidos`
- **THEN** `buscas importar` sai com FONTE_EXTERNA, informa a coleção criada e não grava a
  execução

#### Scenario: Retomada sem duplicar
- **WHEN** `buscas importar` é repetido para uma execução cuja coleção já existe com o mesmo
  identificador e os mesmos registros
- **THEN** a coleção existente é verificada e nenhum item é importado de novo

#### Scenario: Via recusada
- **WHEN** a via configurada recusa a criação de item
- **THEN** `buscas importar` sai com FONTE_EXTERNA, não troca de via e não grava a execução

### Requirement: Importação recusada com STR defasada
`buscas importar`, individual e por manifesto, SHALL conferir, antes do Zotero, se cada STR do
protocolo é a gerada do quadro terminológico da sua faceta. Divergência MUST recusar a execução
com REPROVADO, MUST NOT acessar o Zotero e MUST NOT gravar o registro das execuções nem o cache;
a recusa MUST nomear cada divergência e o comando que a corrige. A STR defasada bloqueia todas as
bases; não há dispensa.

#### Scenario: STR defasada
- **WHEN** a STR da faceta das práticas do processo de ensino-aprendizagem do protocolo traz um
  termo que não consta do quadro dessa faceta e se executa
  `buscas importar --base wos --expressao <id da geral> --arquivo exportacao.ris --retorno 183`
- **THEN** a saída nomeia essa STR e a correção por `termos validar --gravar`, termina com
  REPROVADO, o Zotero não é acessado, e o registro das execuções não muda

### Requirement: Importação recusada com procedimento defasado
`buscas importar`, individual e por manifesto, SHALL conferir, antes do Zotero, se o procedimento
gravado da base da execução é igual à geração a partir da sua fonte. Divergência MUST recusar a
execução com REPROVADO, MUST NOT acessar o Zotero e MUST NOT gravar o registro das execuções nem
o cache; a recusa MUST nomear a divergência e o comando que a corrige. O procedimento defasado
bloqueia só a sua base; não há dispensa.

#### Scenario: Procedimento da base defasado
- **WHEN** o procedimento gravado da Scopus difere da geração e se importa uma execução da
  Scopus
- **THEN** a saída nomeia a Scopus e a correção por `buscas gerar --base scopus --gravar` e termina com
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
`buscas importar` SHALL importar a exportação para a coleção da execução. Em seguida, SHALL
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
- **THEN** `indicadores gerar` e `indicadores medir --sensibilidade` dão o mesmo resultado de antes

### Requirement: Reobtenção da exportação
O download da cópia de uma execução SHALL ler a coleção da execução em RIS, pela via
configurada, e recompô-la com os itens que a deduplicação moveu, buscados pela chave
registrada em `duplicatas`. A cópia MUST ter `registros_lidos` registros. Item movido ausente
da biblioteca, ou contagem diferente, MUST sair com DADOS, sem sobrescrever o cache anterior
e sem calcular. `buscas obter` faz esse download sob pedido, sempre, como `--rebaixar` de uma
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

### Requirement: Coerência entre a versão ativa e o estado gravado
`buscas validar` SHALL calcular a versão ativa de cada par e conferir o `estado` gravado: as
execuções do grupo ativo MUST ser `ativa`; as anteriores MUST ser `vencido` ou `expurgada`; e
nenhuma execução `expurgada` MAY ser mais recente que o grupo ativo. Divergência MUST reprovar,
nomeando a base, a expressão, a execução e os dois valores.

#### Scenario: Estado atrasado
- **WHEN** o registro marca `vencido` uma execução que o cálculo põe na versão ativa
- **THEN** `buscas validar` reprova, nomeando a execução, o estado gravado e o calculado

#### Scenario: Ativa gravada como vencida
- **WHEN** o registro marca `ativa` uma execução anterior ao grupo ativo
- **THEN** `buscas validar` reprova, nomeando a execução e os dois valores

#### Scenario: Expurgada mais recente
- **WHEN** uma execução `expurgada` tem `data_hora` maior que o grupo ativo do par
- **THEN** `buscas validar` reprova, nomeando a execução e o grupo ativo

#### Scenario: Estados coerentes
- **WHEN** o estado gravado coincide com a versão calculada em todos os pares
- **THEN** `buscas validar` não reprova por estado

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

### Requirement: Gravação só no registro da base afetada
`buscas importar`, a deduplicação e o expurgo SHALL gravar só o `execucoes.toml` das bases
cujas execuções mudam, preservando byte a byte o das demais. A deduplicação que move a
duplicata de uma execução SHALL registrá-la no arquivo da base dessa execução.

#### Scenario: Importação numa base
- **WHEN** `buscas importar` registra uma execução da Scopus
- **THEN** só o `execucoes.toml` da pasta `scopus` muda

#### Scenario: Duplicata entre bases
- **WHEN** a deduplicação move da coleção de uma execução da Scopus um item que já estava numa
  execução da WoS
- **THEN** a duplicata fica registrada na execução da Scopus, e o `execucoes.toml` da WoS não
  muda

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

### Requirement: A conferência não exige o cache da exportação
`buscas validar` SHALL NOT reprovar uma execução não vazia só porque a exportação não está no
cache: o `identificador` e a `colecao_zotero` registrados são a via de recuperação da leitura.
A execução com registros e `colecao_zotero` vazio, ou sem `identificador`, MUST reprovar. A
leitura sem cache SHALL baixar a cópia do Zotero e calcular; sem resposta do Zotero, SHALL
prosseguir com o que houver e registrar a exportação como defasagem, nomeando a execução e a
obtenção, pela exigência "Exportação ausente é defasagem, nunca DADOS" de
`vigencia-das-execucoes`.

#### Scenario: Cache ausente não reprova a conferência
- **WHEN** uma execução não vazia tem `identificador` e `colecao_zotero`, e nenhuma cópia dela
  está no cache
- **THEN** `buscas validar` não a reprova por isso

#### Scenario: Leitura sem cache e sem Zotero
- **WHEN** uma análise precisa de uma execução cujo cache não existe e o Zotero não responde
- **THEN** a análise prossegue sem os registros dessa execução, registra a defasagem nomeando
  a execução e a obtenção, e não sai com DADOS por isso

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
