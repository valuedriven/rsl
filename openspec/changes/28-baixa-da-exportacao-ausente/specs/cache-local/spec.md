## MODIFIED Requirements

### Requirement: Cópia local sem Zotero
No modo cache, sem resposta do Zotero, o subcomando SHALL calcular sobre as cópias presentes e
relatá-las não verificadas, com a data da última verificação; MUST NOT tentar de novo e MUST
NOT sair com FONTE_EXTERNA por isso. O instantâneo das sementes ausente sem resposta do Zotero
MUST sair com DADOS, nomeando o arquivo e `sementes sincronizar --gravar`. A cópia de execução
ausente sem resposta do Zotero MUST NOT sair com DADOS: é defasagem registrada, pela exigência
"Exportação ausente é defasagem, nunca DADOS" de `vigencia-das-execucoes`, nomeando a
execução e `buscas obter`. `--copia` fora do modo cache continua sem acesso à rede e sem
conferência.

#### Scenario: Zotero indisponível
- **WHEN** o Zotero não responde e se executa uma análise no modo cache com as cópias presentes
- **THEN** a análise termina com o seu código normal e relata as cópias como não verificadas,
  com a data da última verificação

#### Scenario: Zotero indisponível sem cópia
- **WHEN** o Zotero não responde e o instantâneo das sementes de que o subcomando precisa não
  existe
- **THEN** o subcomando sai com DADOS, nomeando o arquivo e o comando que o grava

#### Scenario: Zotero indisponível sem cópia de execução
- **WHEN** o Zotero não responde e a cópia de uma execução lida não existe, no modo cache
- **THEN** o subcomando prossegue com as cópias presentes e registra a cópia ausente como
  defasagem, nomeando a execução e `buscas obter`, sem sair com DADOS
