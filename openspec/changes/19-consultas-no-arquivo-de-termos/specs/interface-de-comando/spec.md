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

### Requirement: Convenção de nomes
Os subcomandos SHALL ser `<componente> <ação> [opções]`, com a ação no infinitivo, em
português e sem acento, e o componente um nó da hierarquia revisão → entidade → componente,
da lista fechada de componentes. Não há exceção: todo subcomando tem componente e ação, e
nenhum tem argumento posicional. Os arquivos que os subcomandos gravam SHALL seguir estas
regras:

- `snake_case`, em português e sem acento;
- o nome é o substantivo do conteúdo;
- quando há um arquivo por chave (expressão, base), o sufixo é a chave em minúsculas, e
  com duas chaves, a base antes da expressão (`fidelidade_wos_eb2.csv`,
  `sensibilidade_wos.toml`).

O nome de cada arquivo de entrada e de saída SHALL vir do `config.toml`: o das saídas
regeneráveis, de `[saidas]`; o do juízo do pesquisador sobre os resultados, de `[execucao] sensibilidade`.

#### Scenario: Saída por expressão
- **WHEN** `indicadores medir --fidelidade --base wos --expressao EB2 --arquivo e.ris` confere a
  EB2 na WoS
- **THEN** a saída gravada se chama `fidelidade_wos_eb2.csv`

#### Scenario: Planilha de validação
- **WHEN** a configuração é a do projeto
- **THEN** o arquivo de termos, que guarda também a consulta de cada termo, se chama
  `controle_terminologico.toml`, e não há registro de consultas nem arquivo de resultado técnico

#### Scenario: Ação nominal recusada
- **WHEN** se tenta registrar um comando cuja ação é substantivo, como a validação do
  componente `termos`
- **THEN** o nome canônico é `termos validar`, e o substantivo não é aceito como comando

#### Scenario: Arquivo de sensibilidade
- **WHEN** `indicadores medir --sensibilidade --base wos` grava a amostra da WoS
- **THEN** o arquivo se chama `sensibilidade_wos.toml` e o nome vem de `[execucao] sensibilidade`

#### Scenario: Saídas da sensibilidade
- **WHEN** `indicadores medir --sensibilidade --base wos` roda
- **THEN** a visão de leitura se chama `leitura_sensibilidade_wos.md` e a perda
  `perda_wos.csv`, com os nomes de `[saidas] leitura_sensibilidade` e `[saidas] perda`
