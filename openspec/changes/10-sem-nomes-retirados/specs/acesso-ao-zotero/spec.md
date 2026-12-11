## ADDED Requirements

### Requirement: Biblioteca e coleção das buscas lidas da configuração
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

#### Scenario: Chave fora do esquema de [zotero]
- **WHEN** a configuração traz, em `[zotero]`, chave que o esquema não declara
- **THEN** a carga reprova, nomeando a chave como desconhecida, sem procurar a coleção na
  biblioteca das sementes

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

## REMOVED Requirements

### Requirement: Biblioteca e coleção das buscas na configuração
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Biblioteca e coleção das buscas lidas da configuração», com o texto vigente e as recusas como casos da recusa genérica.
