## MODIFIED Requirements

### Requirement: Configuração por entidade
O `config.toml` SHALL localizar cada artefato versionado por uma chave das seções
`[protocolo]`, `[gestao]` (com `[gestao.plano]`), `[execucao]` e `[relato]`, e cada temporário
por `[temporarios]` ou `[saidas]`. Cada uma das quatro seções versionadas SHALL declarar
`pasta`, e toda chave de caminho da seção MUST ficar dentro dela, ou a configuração reprova com
CONFIGURACAO, nomeando a chave e a pasta. `[relato]` guarda as saídas finais da revisão,
geradas ou redigidas.

#### Scenario: Chave fora da pasta da entidade
- **WHEN** `[gestao] pasta = "gestao"` e `[gestao] decisoes` aponta um arquivo em `protocolo/`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[gestao] decisoes` e `[gestao] pasta`

#### Scenario: Configuração do projeto
- **WHEN** a configuração do projeto é lida
- **THEN** `configuracao mostrar` exibe cada chave das cinco seções com o caminho resolvido

### Requirement: Pastas das entidades versionadas
`[protocolo] pasta`, `[gestao] pasta`, `[execucao] pasta` e `[relato] pasta` MUST NOT ficar
dentro de `[temporarios] pasta` nem ser ignoradas pelo `.gitignore` da raiz, e MUST NOT se
sobrepor umas às outras; a violação reprova com CONFIGURACAO, nomeando a chave.

#### Scenario: Execução nos temporários
- **WHEN** `[execucao] pasta` fica dentro de `[temporarios] pasta`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[execucao] pasta` e dizendo que
  o artefato da execução é versionado

#### Scenario: Relato sobreposto ao protocolo
- **WHEN** `[relato] pasta` é igual a `[protocolo] pasta`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando as duas chaves

### Requirement: Pastas das entidades fechadas
`dados validar` MUST reprovar todo arquivo ou pasta sob a pasta de uma seção versionada que
não seja o caminho de uma chave dessa seção, inclusive o resolvido por `{sigla}` para as bases
do protocolo e por `{base}`. A reprovação SHALL nomear o caminho e a seção. Nenhum subcomando
SHALL gravar sob a pasta de uma seção versionada arquivo que não seja o de uma chave.

#### Scenario: Arquivo de apoio na execução
- **WHEN** existe um arquivo `leitura_sensibilidade_wos.md` sob `[execucao] pasta`
- **THEN** `dados validar` reprova, nomeando o arquivo e `[execucao]`

#### Scenario: Pasta de base fora do protocolo
- **WHEN** existe a pasta de busca de uma sigla que a tabela de bases do protocolo não declara
- **THEN** `dados validar` reprova, nomeando a pasta

#### Scenario: Rascunho no relato
- **WHEN** existe um arquivo `rascunho.md` sob `[relato] pasta` sem chave
- **THEN** `dados validar` reprova, nomeando o arquivo e `[relato]`

#### Scenario: Só arquivos das chaves
- **WHEN** as pastas versionadas contêm só os arquivos das chaves
- **THEN** essa dimensão não reprova

#### Scenario: Conferência desligada
- **WHEN** a reprovação de arquivo fora das chaves é desligada no autoteste
- **THEN** o caso do arquivo de apoio na execução falha

### Requirement: Chaves retiradas pela organização por entidade
As seções `[documentos]`, `[documentos.protocolo]`, `[dados]` e `[analise]` e as chaves
`[dados] reservados` e `[protocolo] busca` MUST reprovar com CONFIGURACAO. A mensagem de cada
uma SHALL nomear a chave nova que a substitui, ou dizer que foi retirada.

#### Scenario: Protocolo na seção antiga
- **WHEN** o `config.toml` traz `[documentos.protocolo] busca`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando as chaves
  dos arquivos do protocolo de busca

#### Scenario: Histórico como reservado
- **WHEN** o `config.toml` traz `[dados] reservados`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[gestao] decisoes` e `[gestao] pendencias`
