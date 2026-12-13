## MODIFIED Requirements

### Requirement: Configuração dos registros de validação
`[protocolo] termos` SHALL constar do `config.toml` e apontar o arquivo de termos, que guarda
a consulta e a decisão de cada termo. `[execucao] consultas` MUST NOT ser chave do esquema.

#### Scenario: Chaves presentes
- **WHEN** a configuração do projeto é lida
- **THEN** `[protocolo] termos` resolve o arquivo de termos, e `[execucao] consultas`, se
  presente, reprova como chave desconhecida

#### Scenario: Chave ausente
- **WHEN** o `config.toml` não traz `[protocolo] termos`
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, nomeando a
  chave

#### Scenario: Chave desconhecida em [dados]
- **WHEN** o `config.toml` traz, em `[dados]`, chave que o esquema não declara
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, e a mensagem
  nomeia a chave como desconhecida

#### Scenario: Chave desconhecida em [execucao]
- **WHEN** o `config.toml` traz, em `[execucao]`, chave que o esquema não declara
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, e a mensagem
  nomeia a chave como desconhecida

#### Scenario: Seção fora do esquema
- **WHEN** o `config.toml` traz seção que o esquema não declara
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, e a mensagem
  nomeia a seção como desconhecida

#### Scenario: Caminho alterado
- **WHEN** o pesquisador muda `[protocolo] termos`
- **THEN** `termos validar --gravar` grava no caminho novo, e o caminho antigo não é lido
