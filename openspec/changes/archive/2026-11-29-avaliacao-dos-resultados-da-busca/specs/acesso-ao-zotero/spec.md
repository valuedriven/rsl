## MODIFIED Requirements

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
