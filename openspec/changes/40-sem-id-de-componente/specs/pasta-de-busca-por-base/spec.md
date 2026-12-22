## MODIFIED Requirements

### Requirement: Pasta da base localizada pela sigla
A pasta de cada base SHALL ser localizada pela sigla da tabela de bases do protocolo, no
padrão `[execucao] buscas` do `config.toml`, que MUST conter `{sigla}`. No projeto, a
pasta de cada base fica em `[execucao] pasta`. Padrão sem `{sigla}` MUST terminar com CONFIGURACAO, nomeando a
chave. Pasta ausente MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando a base e o caminho.

#### Scenario: Pasta da WoS
- **WHEN** a configuração é a do projeto e a tabela de bases traz `wos`
- **THEN** a pasta da WoS é a pasta `wos` de `[execucao] buscas`

#### Scenario: Padrão sem a sigla
- **WHEN** `[execucao] buscas = "buscas"`
- **THEN** o comando termina com CONFIGURACAO, nomeando `[execucao] buscas`

#### Scenario: Pasta ausente
- **WHEN** a tabela de bases traz `eric` e a pasta `eric` de `[execucao] buscas` não existe
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando o id da base, `eric` e o caminho
