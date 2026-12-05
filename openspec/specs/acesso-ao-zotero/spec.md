# acesso-ao-zotero Specification

## Purpose

Dar ao projeto um acesso único ao Zotero, fonte das referências da revisão, por via local ou
web escolhida na configuração. Organizar nele as coleções da revisão, identificar cada
execução de busca de modo reprodutível e guardar fora do controle de versão o que se obtém
dele para leitura local.

## Requirements

### Requirement: Via de acesso ao Zotero configurável
Todo acesso ao Zotero SHALL usar a via de `[zotero] acesso`, `local` (o Zotero da máquina do
pesquisador) ou `web` (a API web), para ler e para escrever. Com as duas vias, os caminhos de
biblioteca e de coleção SHALL ser os mesmos de `[zotero]`. Valor fora de `local` e `web`
MUST reprovar a configuração com CONFIGURACAO, nomeando a chave.

#### Scenario: Via local
- **WHEN** `[zotero] acesso = "local"` e se executa `sementes sincronizar`
- **THEN** a coleção de `[zotero] seeds_collection` é lida do Zotero da máquina, e nenhum
  pedido vai à API web

#### Scenario: Via web
- **WHEN** `[zotero] acesso = "web"` e se executa `sementes sincronizar`
- **THEN** a coleção é lida da API web, com a chave da API

#### Scenario: Valor fora do esquema
- **WHEN** `[zotero] acesso = "nuvem"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[zotero] acesso` e os valores
  aceitos

### Requirement: Chave da API só na via web
A chave da API web SHALL ser lida só quando a via é `web`. Com a via `local`, nenhum
subcomando SHALL ler a variável `ZOTERO_API_KEY`, a leitura MUST NOT ler variável nem o
`.env`, e a ausência da chave MUST NOT impedir a leitura.

#### Scenario: Via local sem chave
- **WHEN** `[zotero] acesso = "local"`, `ZOTERO_API_KEY` não está definida e não há `.env`
- **THEN** `sementes sincronizar` não sai com CONFIGURACAO por falta da chave

### Requirement: Credenciais da escrita pela via local
A escrita pela via `local` SHALL enviar a chave da API local (`ZOTERO_LOCAL_API_KEY`) e o
identificador do servidor (`ZOTERO_SERVER_ID`), lidos da variável de ambiente ou do `.env`,
com as guardas da chave web, só no primeiro pedido de escrita. A leitura MUST NOT enviá-los. A
falta de qualquer dos dois MUST fazer o subcomando sair com CONFIGURACAO, nomeando as
variáveis, antes de qualquer pedido de escrita. A chave local MUST NOT ser gravada nem
impressa.

#### Scenario: Escrita local com as credenciais
- **WHEN** `[zotero] acesso = "local"`, as duas variáveis estão no `.env` e se executa
  `sementes sincronizar --gravar`
- **THEN** cada pedido de escrita leva `Zotero-API-Key` com a chave local e
  `Zotero-Server-ID`, e os pedidos de leitura não levam nenhum dos dois

#### Scenario: Escrita local sem as credenciais
- **WHEN** `[zotero] acesso = "local"`, falta `ZOTERO_LOCAL_API_KEY` e se executa
  `sementes sincronizar --gravar`
- **THEN** o subcomando sai com CONFIGURACAO, nomeando as duas variáveis, e nenhum pedido de
  escrita é feito

### Requirement: Mesmas regras de acesso nas duas vias
Nas duas vias, o acesso SHALL fazer uma requisição por vez, sem nova tentativa. Erro de rede,
resposta fora do esperado, conflito de versão, limite de uso, pedido de espera ou falta de
permissão MUST interromper o subcomando com FONTE_EXTERNA, nomeando a via e o pedido.

#### Scenario: Zotero local fechado
- **WHEN** `[zotero] acesso = "local"` e o Zotero da máquina não responde
- **THEN** o subcomando sai com FONTE_EXTERNA, a mensagem nomeia a via local e diz que o
  Zotero tem de estar aberto com o acesso local habilitado, e nenhum pedido vai à API web

#### Scenario: Pedido de espera
- **WHEN** a resposta traz pedido de espera, em qualquer das vias
- **THEN** o subcomando para sem novo pedido e relata o que já foi feito

### Requirement: Mesma via em toda a sessão
A premissa SHALL ser manter a mesma via (`local` ou `web`) em toda a sessão de trabalho com o
Zotero. `sementes sincronizar --gravar` SHALL regravar a cópia pela via de `[zotero] acesso`
antes da etapa de complemento, e a etapa de complemento MUST recusar com DADOS, antes de
qualquer pedido ao Zotero, a cópia lida por via diferente; a cópia sem a via registrada conta
como lida pela via `web`. A etapa de cópia SHALL avisar, no relato, quando a cópia anterior
foi lida por outra via.

#### Scenario: Completar com cópia de outra via
- **WHEN** `[zotero] acesso = "local"`, a cópia anterior foi lida pela via `web` e se executa
  `sementes sincronizar --gravar`
- **THEN** a cópia é regravada pela via `local` antes do complemento, com o aviso da troca de
  via, e nenhum pedido de escrita do complemento usa versão de item lida pela via `web`

#### Scenario: Troca de via na cópia
- **WHEN** a cópia anterior foi lida pela via `web` e se executa `sementes sincronizar
  --gravar` pela via `local`
- **THEN** o relato avisa que a versão não se compara entre vias e que a ordem das etiquetas
  pode diferir sem mudança de conteúdo

### Requirement: Escrita sem troca de via
A escrita no Zotero SHALL usar só a via configurada. Quando a via recusa a escrita, o
subcomando MUST sair com FONTE_EXTERNA, nomeando a via e a recusa, e MUST NOT repetir a escrita
pela outra via.

#### Scenario: Via local recusa escrita
- **WHEN** `[zotero] acesso = "local"`, se executa `sementes sincronizar --gravar` e o Zotero da
  máquina recusa o pedido de escrita
- **THEN** o subcomando sai com FONTE_EXTERNA, nada é gravado pela API web, e a mensagem
  indica conferir as credenciais locais ou escrever com a via `web` na configuração

### Requirement: Coleções da revisão no Zotero
As referências da revisão SHALL ficar em duas coleções: a das sementes (`[zotero]
seeds_collection`) e a das buscas. Dentro da das buscas, há uma subcoleção por base, nomeada
pela sigla da base no protocolo. Dentro de cada base, há uma coleção por execução, cujo nome
começa pelo identificador da execução.

#### Scenario: Coleção de uma execução
- **WHEN** uma execução da base com sigla `wos` tem o identificador `3f9a0c1d2e7b`
- **THEN** a coleção dela fica dentro da subcoleção `wos` da coleção das buscas, e o nome
  começa por `3f9a0c1d2e7b`

### Requirement: Biblioteca e coleção das buscas na configuração
Toda biblioteca SHALL valer na forma `groups/<id>` ou `users/<id>`; outra forma, inclusive o
endereço da biblioteca de grupo no site, MUST reprovar a configuração com CONFIGURACAO,
nomeando a chave. Toda coleção SHALL valer como chave do Zotero de oito caracteres maiúsculos;
outra forma MUST reprovar do mesmo modo. `[zotero] seeds_library`, `[zotero] seeds_collection`,
`[zotero] search_library` e `[zotero] search_collection` SHALL ser obrigatórias: ausente, a
carga reprova com CONFIGURACAO, nomeando a chave. A coleção das buscas SHALL ser a de chave
`[zotero] search_collection`, na raiz da biblioteca de `[zotero] search_library`, sem padrão
para outra biblioteca.

#### Scenario: Par biblioteca e coleção das buscas
- **WHEN** `[zotero] search_library = "groups/6781444"` e
  `[zotero] search_collection = "GSHTCVXN"`
- **THEN** a coleção das buscas é a de chave `GSHTCVXN` na raiz de `groups/6781444`

#### Scenario: Biblioteca das buscas pelo endereço do site
- **WHEN** `[zotero] search_library = "https://www.zotero.org/groups/6781444/modelagem-educacional"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[zotero] search_library`: só
  valem `groups/<id>` e `users/<id>`

#### Scenario: Nome da coleção recusado no lugar da chave
- **WHEN** `[zotero] search_collection = "buscas"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[zotero] search_collection`

#### Scenario: Chave antiga de biblioteca das buscas
- **WHEN** a configuração traz `[zotero] library`
- **THEN** a carga reprova nomeando a chave antiga e `[zotero] search_library` como o novo
  nome, sem procurar a coleção na biblioteca das sementes

#### Scenario: Biblioteca das buscas omitida
- **WHEN** `[zotero] search_library` não está na configuração
- **THEN** a carga reprova com CONFIGURACAO, nomeando `[zotero] search_library`

#### Scenario: Nome da coleção das buscas ausente
- **WHEN** `[zotero] search_collection` não está na configuração
- **THEN** a carga reprova com CONFIGURACAO, nomeando `[zotero] search_collection`

#### Scenario: Biblioteca fora da forma
- **WHEN** `[zotero] search_library = "modelagem-educacional"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[zotero] search_library`

#### Scenario: Bibliotecas distintas sem interferência
- **WHEN** `[zotero] seeds_library = "groups/5969244"` e
  `[zotero] search_library = "groups/6781444"`
- **THEN** as sementes são lidas de `groups/5969244` e a coleção das buscas, de
  `groups/6781444`

### Requirement: Coleção localizada pelo nome, sem escolha entre homônimas
A coleção de uma base ou de uma execução SHALL ser localizada pelo nome dentro da coleção-mãe.
Só um subcomando que escreve no Zotero SHALL criá-la quando não existe. Duas coleções-filhas
com o mesmo nome, ou com o mesmo identificador no início do nome, MUST fazer o subcomando sair
com DADOS, nomeando as duas, sem escolher uma.

#### Scenario: Subcoleção da base inexistente na leitura
- **WHEN** um subcomando só de leitura procura a subcoleção de uma base e ela não existe
- **THEN** o subcomando sai com DADOS, nomeando a base e a coleção das buscas, e nada é criado

#### Scenario: Homônimas
- **WHEN** a coleção das buscas tem duas subcoleções nomeadas `wos`
- **THEN** o subcomando sai com DADOS e nomeia as chaves das duas coleções

### Requirement: Coleção da configuração conferida antes do uso
Quem precisa de uma coleção SHALL conferir que o par biblioteca e chave existe na biblioteca
configurada antes de qualquer leitura ou escrita. Par inexistente MUST fazer o subcomando sair
com DADOS, nomeando biblioteca e chave, sem criar nada. A coleção das buscas MUST estar na
raiz da biblioteca: chave de subcoleção MUST sair com DADOS.

#### Scenario: Chave inexistente na biblioteca
- **WHEN** a coleção de `[zotero] seeds_collection` não existe em `[zotero] seeds_library`
- **THEN** `sementes sincronizar` sai com DADOS, nomeando a biblioteca e a chave, e nada é
  gravado

#### Scenario: Chave da coleção das buscas inexistente
- **WHEN** `[zotero] search_collection` não existe em `[zotero] search_library`
- **THEN** o subcomando que precisa da coleção das buscas sai com DADOS nomeando os dois

#### Scenario: Chave de subcoleção no lugar da coleção das buscas
- **WHEN** `[zotero] search_collection` identifica uma coleção dentro de outra, e não uma da
  raiz
- **THEN** o subcomando sai com DADOS, nomeando a chave e dizendo que a coleção das buscas
  fica na raiz

### Requirement: Identificador da execução calculado
O identificador de uma execução SHALL ser calculado, e não atribuído: são os 12 primeiros
caracteres hexadecimais do SHA-256 da sigla da base, do identificador da expressão, da data e
hora da execução e da lista ordenada das chaves dos registros exportados, com as repetições.
A chave de um registro é a da deduplicação: o DOI normalizado ou, sem DOI, o título
normalizado.

#### Scenario: Ordem dos registros indiferente
- **WHEN** a mesma exportação é lida com os registros em outra ordem
- **THEN** o identificador é o mesmo

#### Scenario: Um registro a mais
- **WHEN** duas exportações da mesma base, expressão e data e hora diferem em um registro
- **THEN** os identificadores diferem

#### Scenario: Mesma consulta em outro dia
- **WHEN** a mesma expressão é executada na mesma base em dois dias e devolve os mesmos
  registros
- **THEN** as duas execuções têm identificadores diferentes

### Requirement: Pasta de temporários fora do controle de versão
O que se obtém do Zotero para leitura local e as saídas regeneráveis SHALL ficar na pasta de
`[dados] temporarios`. A configuração MUST reprovar com CONFIGURACAO quando essa pasta, dentro
da raiz do projeto, não está listada no `.gitignore` da raiz, ou quando `[dados] execucoes`
ou `[saidas] pasta` aponta caminho fora dela. Pasta fora da raiz do projeto SHALL dispensar o
`.gitignore`, porque não entra no controle de versão.

#### Scenario: Pasta fora do projeto
- **WHEN** `[dados] temporarios` aponta uma pasta fora da raiz do projeto, `[dados] execucoes`
  fica dentro dela e o `.gitignore` não a lista
- **THEN** a configuração não reprova

#### Scenario: Pasta fora do .gitignore
- **WHEN** `[dados] temporarios = "tmp"` e o `.gitignore` não lista `tmp/`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando a pasta e o `.gitignore`

#### Scenario: Cache das exportações em data/
- **WHEN** `[dados] execucoes = "data/execucoes"` e `[dados] temporarios = "tmp"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[dados] execucoes`

#### Scenario: Saídas regeneráveis em data/
- **WHEN** `[saidas] pasta = "data"` e `[dados] temporarios = "tmp"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[saidas] pasta`

#### Scenario: Saídas regeneráveis dentro dos temporários
- **WHEN** `[saidas] pasta = "tmp"` e `[dados] temporarios = "tmp"`
- **THEN** a configuração não reprova por essa chave

### Requirement: Exportação de uma execução obtida do Zotero
A exportação de uma execução que tem coleção no Zotero SHALL ser obtida dessa coleção, em RIS,
pela via configurada, e gravada no cache, em `[dados] execucoes`, por base, com o
identificador da execução no nome. O arquivo SHALL ser substituído só depois de gravado por
inteiro. Conteúdo que contenha a chave da API MUST NOT ser gravado.

#### Scenario: Exportação obtida
- **WHEN** se obtém a exportação da execução `3f9a0c1d2e7b` da base `wos`
- **THEN** o arquivo fica no cache, na pasta da base `wos`, com `3f9a0c1d2e7b` no nome, e é
  legível pelo leitor de RIS das análises

#### Scenario: Coleção sem itens
- **WHEN** a coleção da execução não tem itens, por estar vazia ou não existir mais
- **THEN** a obtenção sai com DADOS, e nada é gravado no cache

#### Scenario: Interrupção no meio
- **WHEN** a obtenção é interrompida antes do fim
- **THEN** o arquivo anterior do cache continua intacto, e não fica arquivo parcial com o nome
  final

### Requirement: Análises leem a cópia conferida com o Zotero
Todo subcomando que lê exportações de execução SHALL, antes de calcular, conferir com o
Zotero cada cópia local de que precisa (de cada execução e da coleção de sementes), pelo
marcador gravado com a cópia. A cópia SHALL ser baixada de novo quando:
- não existir;
- não tiver marcador;
- tiver sido lida por outra via;
- o Zotero indicar mudança desde a versão do marcador.

Com `--force`, todas as cópias SHALL ser baixadas de novo, sem conferência. A execução de
retorno zero, que não tem coleção no Zotero nem exportação, MUST NOT ser conferida: vale como
zero registros. `projeto mostrar` e `projeto avaliar` MUST NOT conferir cópia nem acessar o
Zotero: leem a cópia existente, como antes. Falha de acesso ao Zotero MUST fazer o subcomando
sair com FONTE_EXTERNA antes de qualquer cálculo, sem nova tentativa e sem usar a cópia não
conferida. A saída SHALL dizer, por cópia, se foi reaproveitada ou baixada, e por quê.

#### Scenario: Cache ausente
- **WHEN** uma execução registrada tem coleção no Zotero e nenhuma cópia dela está no disco
- **THEN** `expressoes derivar` baixa a cópia do Zotero, grava o marcador e calcula

#### Scenario: Execução registrada só com arquivo
- **WHEN** uma execução registrada tem `registros_lidos` zero e não tem coleção no Zotero
- **THEN** `expressoes derivar`, `sensibilidade medir` e `dados validar` a leem como zero
  registros, sem conferir cópia nem acessar o Zotero

#### Scenario: Dossiê sem rede
- **WHEN** se executa `projeto mostrar` ou `projeto avaliar` com a cópia das execuções presente
  e sem acesso ao Zotero
- **THEN** o cálculo usa a cópia existente, sem conferir, e nada é baixado

#### Scenario: Nada mudou no Zotero
- **WHEN** todas as cópias têm marcador e o Zotero não mudou desde a versão marcada
- **THEN** `indicadores gerar` reaproveita as cópias, nenhum item é baixado, e a saída diz
  "atualizada" para cada uma

#### Scenario: Item alterado na coleção
- **WHEN** um item de uma coleção de execução foi alterado no Zotero depois da cópia
- **THEN** só a cópia dessa execução é baixada de novo, e a saída nomeia a execução e o
  motivo

#### Scenario: Força
- **WHEN** se executa `indicadores gerar --force`
- **THEN** todas as cópias são baixadas de novo, mesmo sem mudança no Zotero

#### Scenario: Zotero fechado
- **WHEN** `[zotero] acesso = "local"`, o Zotero não está aberto e se executa
  `indicadores gerar`
- **THEN** a saída termina com FONTE_EXTERNA, nomeia a via, e nenhum indicador é calculado

### Requirement: Marcador de atualização da cópia
Cada cópia baixada do Zotero SHALL ter um marcador gravado junto, com estes dados:
- biblioteca, coleção e via;
- versão da biblioteca na leitura;
- versão de cada item lido, inclusive os itens movidos pela deduplicação;
- data e hora da leitura.

O marcador SHALL ser gravado depois da cópia, e só se ela foi gravada inteira. A conferência
SHALL tratar como desatualizada a cópia em que um destes casos ocorre:
- a versão de algum item difere da marcada;
- entrou ou saiu item da coleção;
- algum item marcado foi apagado da biblioteca.

Mudança só em itens fora da coleção MUST NOT forçar novo download.

#### Scenario: Mudança em outra coleção
- **WHEN** a biblioteca mudou de versão só por alteração num item de outra coleção
- **THEN** a cópia é reaproveitada e marcada como atualizada

#### Scenario: Item retirado da coleção
- **WHEN** um item da execução foi retirado da coleção no Zotero
- **THEN** a cópia é baixada de novo, e a conferência de `registros_lidos` reprova com DADOS

#### Scenario: Download interrompido
- **WHEN** o download da cópia é interrompido
- **THEN** a cópia e o marcador anteriores ficam intactos e o subcomando sai sem calcular
