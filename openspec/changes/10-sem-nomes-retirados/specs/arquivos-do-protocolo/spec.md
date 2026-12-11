## ADDED Requirements

### Requirement: Protocolo de busca lido dos arquivos por entidade
O protocolo de busca SHALL ser lido dos arquivos das chaves `[protocolo] questoes`,
`controle_terminologico`, `expressoes`, `criterios`, `revocacao`, `fontes`, `procedimentos` e
`instrumentos`, todos TOML. Arquivo ausente MUST terminar com CONFIGURACAO, nomeando a chave e
o caminho.

#### Scenario: Protocolo do projeto
- **WHEN** a configuração aponta os oito arquivos e eles estão na forma da gramática
- **THEN** `projeto mostrar --configuracao` exibe os parâmetros do protocolo, lidos dos oito arquivos

#### Scenario: Chave fora do esquema de [protocolo]
- **WHEN** a configuração traz, em `[protocolo]`, chave que não está entre as oito do esquema
- **THEN** qualquer subcomando sai com CONFIGURACAO, nomeando a chave como desconhecida e as
  oito chaves do esquema

#### Scenario: Arquivo ausente
- **WHEN** o arquivo de `[protocolo] criterios` não existe
- **THEN** o subcomando sai com CONFIGURACAO, nomeando a chave e o caminho

## REMOVED Requirements

### Requirement: Protocolo de busca em arquivos por entidade
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Protocolo de busca lido dos arquivos por entidade», com o texto vigente e as recusas como casos da recusa genérica.
