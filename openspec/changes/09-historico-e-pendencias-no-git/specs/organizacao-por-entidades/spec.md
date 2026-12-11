## MODIFIED Requirements

### Requirement: Configuração por entidade
O `config.toml` SHALL localizar cada artefato versionado por uma chave das seções
`[protocolo]`, `[gestao]` (com `[gestao.plano]`), `[execucao]` e `[relato]`, e cada temporário
por `[temporarios]` ou `[saidas]`. Cada uma das quatro seções versionadas SHALL declarar
`pasta`, e toda chave de caminho da seção MUST ficar dentro dela, ou a configuração reprova com
CONFIGURACAO, nomeando a chave e a pasta. `[relato]` guarda as saídas finais da revisão,
geradas ou redigidas.

#### Scenario: Chave fora da pasta da entidade
- **WHEN** `[gestao] pasta = "gestao"` e `[gestao] avaliacao` aponta um arquivo em `protocolo/`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[gestao] avaliacao` e `[gestao] pasta`

#### Scenario: Configuração do projeto
- **WHEN** a configuração do projeto é lida
- **THEN** `configuracao mostrar` exibe cada chave das cinco seções com o caminho resolvido

## ADDED Requirements

### Requirement: Sem arquivo de decisões nem de pendências
`[gestao]` MUST NOT ter chave de histórico de decisões nem de registro de pendências. As chaves
`[gestao] decisoes` e `[gestao] pendencias` MUST reprovar com CONFIGURACAO como chave
desconhecida em `[gestao]`. Nenhum subcomando
SHALL ler ou gravar arquivo de decisões ou de pendências registradas.

#### Scenario: Chave do histórico presente
- **WHEN** o `config.toml` traz `[gestao] decisoes`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando a chave
  como desconhecida em `[gestao]`

#### Scenario: Chave das pendências presente
- **WHEN** o `config.toml` traz `[gestao] pendencias`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando a chave
  como desconhecida em `[gestao]`

#### Scenario: Arquivo antigo na pasta da gestão
- **WHEN** existe `decisoes_metodologicas.md` ou `pendencias.json` sob `[gestao] pasta`
- **THEN** `dados validar` reprova, nomeando o arquivo e `[gestao]`, porque nenhuma chave o
  declara
