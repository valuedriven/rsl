# Spec Delta

## MODIFIED Requirements

### Requirement: Via de acesso ao Zotero configurável
Todo acesso ao Zotero SHALL usar a via de `[zotero] acesso`, `local` (o Zotero da máquina do
pesquisador) ou `web` (a API web), para ler e para escrever. Com as duas vias, os caminhos de
biblioteca e de coleção SHALL ser os mesmos de `[zotero]`. Valor fora de `local` e `web`
MUST reprovar a configuração com CONFIGURACAO, nomeando a chave.

#### Scenario: Via local
- **WHEN** `[zotero] acesso = "local"` e se executa `sementes copiar`
- **THEN** a coleção de `[zotero] seeds_collection` é lida do Zotero da máquina, e nenhum
  pedido vai à API web

#### Scenario: Via web
- **WHEN** `[zotero] acesso = "web"` e se executa `sementes copiar`
- **THEN** a coleção é lida da API web, com a chave da API

#### Scenario: Valor fora do esquema
- **WHEN** `[zotero] acesso = "nuvem"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[zotero] acesso` e os valores
  aceitos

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

## ADDED Requirements

### Requirement: Coleção da configuração conferida antes do uso
Quem precisa de uma coleção SHALL conferir que o par biblioteca e chave existe na biblioteca
configurada antes de qualquer leitura ou escrita. Par inexistente MUST fazer o subcomando sair
com DADOS, nomeando biblioteca e chave, sem criar nada. A coleção das buscas MUST estar na
raiz da biblioteca: chave de subcoleção MUST sair com DADOS.

#### Scenario: Chave inexistente na biblioteca
- **WHEN** a coleção de `[zotero] seeds_collection` não existe em `[zotero] seeds_library`
- **THEN** `sementes copiar` sai com DADOS, nomeando a biblioteca e a chave, e nada é
  gravado

#### Scenario: Chave da coleção das buscas inexistente
- **WHEN** `[zotero] search_collection` não existe em `[zotero] search_library`
- **THEN** o subcomando que precisa da coleção das buscas sai com DADOS nomeando os dois

#### Scenario: Chave de subcoleção no lugar da coleção das buscas
- **WHEN** `[zotero] search_collection` identifica uma coleção dentro de outra, e não uma da
  raiz
- **THEN** o subcomando sai com DADOS, nomeando a chave e dizendo que a coleção das buscas
  fica na raiz
