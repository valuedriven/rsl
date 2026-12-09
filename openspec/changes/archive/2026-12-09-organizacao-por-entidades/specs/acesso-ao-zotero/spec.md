## MODIFIED Requirements

### Requirement: Pasta de temporários fora do controle de versão
O que se obtém do Zotero para leitura local e as saídas regeneráveis SHALL ficar na pasta de
`[temporarios] pasta`. A configuração MUST reprovar com CONFIGURACAO quando essa pasta, dentro
da raiz do projeto, não está listada no `.gitignore` da raiz, ou quando `[temporarios] execucoes`
ou `[saidas] pasta` aponta caminho fora dela. Pasta fora da raiz do projeto SHALL dispensar o
`.gitignore`, porque não entra no controle de versão.

#### Scenario: Pasta fora do projeto
- **WHEN** `[temporarios] pasta` aponta uma pasta fora da raiz do projeto, `[temporarios] execucoes`
  fica dentro dela e o `.gitignore` não a lista
- **THEN** a configuração não reprova

#### Scenario: Pasta fora do .gitignore
- **WHEN** `[temporarios] pasta = "tmp"` e o `.gitignore` não lista `tmp/`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando a pasta e o `.gitignore`

#### Scenario: Cache das exportações em data/
- **WHEN** `[temporarios] execucoes = "data/execucoes"` e `[temporarios] pasta = "tmp"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[temporarios] execucoes`

#### Scenario: Saídas regeneráveis em data/
- **WHEN** `[saidas] pasta = "data"` e `[temporarios] pasta = "tmp"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[saidas] pasta`

#### Scenario: Saídas regeneráveis dentro dos temporários
- **WHEN** `[saidas] pasta = "tmp"` e `[temporarios] pasta = "tmp"`
- **THEN** a configuração não reprova por essa chave

### Requirement: Exportação de uma execução obtida do Zotero
A exportação de uma execução que tem coleção no Zotero SHALL ser obtida dessa coleção, em RIS,
pela via configurada, e gravada no cache, em `[temporarios] execucoes`, por base, com o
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
