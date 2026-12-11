## MODIFIED Requirements

### Requirement: Protocolo de busca em arquivos por entidade
O protocolo de busca SHALL ser lido dos arquivos das chaves `[protocolo] questoes`,
`controle_terminologico`, `expressoes`, `criterios`, `revocacao`, `fontes`, `procedimentos` e
`instrumentos`, todos TOML. Arquivo ausente MUST terminar com CONFIGURACAO, nomeando a chave e
o caminho. A chave `[protocolo] busca` MUST reprovar com CONFIGURACAO, nomeando as chaves que a
substituem.

#### Scenario: Protocolo do projeto
- **WHEN** a configuração aponta os oito arquivos e eles estão na forma da gramática
- **THEN** `projeto mostrar --configuracao` exibe os mesmos parâmetros, com os mesmos valores, que o
  protocolo de busca em Markdown produzia antes da decomposição

#### Scenario: Chave antiga
- **WHEN** a configuração ainda traz `[protocolo] busca`
- **THEN** qualquer subcomando sai com CONFIGURACAO, nomeando `[protocolo] busca` e as oito
  chaves novas

#### Scenario: Arquivo ausente
- **WHEN** o arquivo de `[protocolo] criterios` não existe
- **THEN** o subcomando sai com CONFIGURACAO, nomeando a chave e o caminho
