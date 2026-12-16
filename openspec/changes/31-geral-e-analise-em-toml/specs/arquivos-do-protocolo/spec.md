## REMOVED Requirements

### Requirement: Protocolo de busca lido dos arquivos por entidade
**Reason**: o protocolo lido dos arquivos passa a incluir as informações gerais e a análise,
que não são protocolo de busca.
**Migration**: substituído por "Protocolo lido dos arquivos por entidade".

## ADDED Requirements

### Requirement: Protocolo lido dos arquivos por entidade
O protocolo SHALL ser lido dos arquivos das chaves `[protocolo] geral`, `questoes`,
`controle_terminologico`, `expressoes`, `criterios`, `revocacao`, `fontes`, `procedimentos`,
`instrumentos` e `analise`, todos TOML. Arquivo ausente MUST terminar com CONFIGURACAO,
nomeando a chave e o caminho. Todo subcomando que lê o protocolo SHALL conferir os dez
arquivos pelo esquema, inclusive os que ele não usa.

#### Scenario: Protocolo do projeto lido dos dez arquivos
- **WHEN** a configuração aponta os dez arquivos e eles estão na forma da gramática
- **THEN** `projeto mostrar --configuracao` exibe os parâmetros do protocolo, sem reprovação

#### Scenario: Chave desconhecida em [protocolo]
- **WHEN** a configuração traz, em `[protocolo]`, chave que não está no esquema
- **THEN** qualquer subcomando sai com CONFIGURACAO, nomeando a chave como desconhecida e as
  chaves do esquema

#### Scenario: Arquivo do protocolo ausente
- **WHEN** o arquivo de `[protocolo] analise` não existe
- **THEN** o subcomando sai com CONFIGURACAO, nomeando a chave e o caminho

#### Scenario: Informações gerais fora do esquema
- **WHEN** `[protocolo] geral` traz um campo desconhecido
- **THEN** `protocolo validar` sai com PROTOCOLO_ILEGIVEL, nomeando `[protocolo] geral`, a
  tabela e o campo

#### Scenario: Análise em Markdown
- **WHEN** `[protocolo] analise` aponta um arquivo que não é TOML
- **THEN** a leitura do protocolo sai com PROTOCOLO_ILEGIVEL, nomeando `[protocolo] analise`

#### Scenario: Conferência do esquema desligada
- **WHEN** a conferência de `[protocolo] geral` pelo esquema é desligada no autoteste
- **THEN** o caso do campo desconhecido falha
