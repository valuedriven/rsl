## MODIFIED Requirements

### Requirement: Configuração dos registros da validação
`[dados] consultas` e `[dados] termos` SHALL constar do `config.toml` e apontar o registro de
consultas terminológicas e o arquivo de termos. A chave `[dados] validacao` MUST reprovar com
CONFIGURACAO, e a mensagem MUST nomear `[dados] consultas` e `[dados] termos` e a migração
(`termos migrar`). A chave `[dados] consulta_terminologica` MUST reprovar com CONFIGURACAO, e a
mensagem MUST dizer que o resultado técnico foi absorvido pelo registro de `[dados]
consultas`. A seção `[planilha]` MUST reprovar com mensagem que nomeia `[dados] consultas`.

#### Scenario: Chaves presentes
- **WHEN** a configuração do projeto é lida
- **THEN** `[dados] consultas` resolve o registro de consultas, e `[dados] termos`, o arquivo
  de termos

#### Scenario: Chave ausente
- **WHEN** o `config.toml` não traz `[dados] termos`
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, nomeando a
  chave

#### Scenario: Chave anterior do registro
- **WHEN** o `config.toml` traz `[dados] validacao`
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, e a mensagem
  nomeia as duas chaves novas e `termos migrar`

#### Scenario: Resultado técnico retirado
- **WHEN** o `config.toml` traz `[dados] consulta_terminologica`
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, e a mensagem
  nomeia `[dados] consultas`

#### Scenario: Seção retirada
- **WHEN** o `config.toml` traz a seção `[planilha]`
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, e a mensagem
  nomeia `[dados] consultas`

#### Scenario: Caminho alterado
- **WHEN** o pesquisador muda `[dados] consultas`
- **THEN** `termos validar --gravar` grava no caminho novo, e o caminho antigo não é lido

### Requirement: Chave de flexões fora de documentos
As chaves `[documentos] flexoes` e `[dados] flexoes` MUST reprovar a configuração com
CONFIGURACAO, e a mensagem SHALL dizer que as exceções de flexão passaram ao arquivo de termos
(`[dados] termos`) e nomear `termos migrar`.

#### Scenario: Configuração antiga
- **WHEN** o `config.toml` traz `[dados] flexoes`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[dados] termos` e `termos migrar`

## ADDED Requirements

### Requirement: Migração lê a configuração anterior
`termos migrar` SHALL ser o único subcomando que roda com as chaves anteriores
(`[dados] validacao` e `[dados] flexoes`) ainda presentes no `config.toml`, e com `[dados]
termos` e `[dados] consultas` já declaradas. Os caminhos de origem vêm dos argumentos, e não
das chaves anteriores. Depois da migração, o pesquisador retira as chaves anteriores e os
arquivos anteriores; `dados validar` reprova o arquivo anterior que permanecer em `data/`.

#### Scenario: Migração com a configuração de transição
- **WHEN** o `config.toml` traz as quatro chaves, e se executa `termos migrar … --gravar`
- **THEN** a migração roda, e qualquer outro subcomando termina com CONFIGURACAO, nomeando as
  chaves anteriores

#### Scenario: Arquivo anterior esquecido
- **WHEN** a migração terminou, as chaves anteriores saíram, e `data/flexoes.toml` continua
  no lugar
- **THEN** `dados validar` reprova, nomeando o arquivo
