## MODIFIED Requirements

### Requirement: Fonte localizada pela sigla
A fonte do procedimento de cada base SHALL ser o conjunto dos três arquivos editáveis da
pasta da base (`pasta-de-busca-por-base`): `adaptador.toml`, `sondagens.toml` e
`estrategia.toml`, localizados pela sigla no padrão `[execucao] buscas` do `config.toml`. A
prosa da fonte fica nos próprios arquivos, na tabela `[prosa]` de cada um. Arquivo
inexistente MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a base e o caminho procurado.

#### Scenario: Fonte ausente
- **WHEN** a tabela de bases do protocolo traz `eric` e não existe
  o `adaptador.toml` da pasta `eric` de `[execucao] buscas`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando BD3, `eric` e o caminho

#### Scenario: Padrão sem a sigla
- **WHEN** `[execucao] buscas` não contém `{sigla}`
- **THEN** o comando termina com CONFIGURACAO, nomeando a chave

#### Scenario: Pasta antiga deixada para trás
- **WHEN** existem a pasta `wos` de `[execucao] buscas` e o arquivo `docs/procedimentos/wos.toml`
- **THEN** a leitura da WoS usa só a pasta, e a configuração não tem chave que aponte o
  arquivo antigo
