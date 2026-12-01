# Spec Delta

## MODIFIED Requirements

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
