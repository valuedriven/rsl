# Spec Delta

## MODIFIED Requirements

### Requirement: Convenção de nomes
Os subcomandos SHALL ser `grupo ação` quando houver grupo natural, com a ação no infinitivo,
em português e sem acento; o topo pode ser verbo quando não houver grupo. O grupo SHALL
nomear o artefato ou domínio (`documentos`, `dados`, `projeto`, `configuracao`, `termos`,
`strings`, `catalogo`, `aderencia`, `busca`, `conferencia`). Os arquivos que os subcomandos
gravam SHALL seguir estas regras:

- `snake_case`, em português e sem acento;
- o nome é o substantivo do conteúdo;
- quando há um arquivo por chave (expressão, base), o sufixo é a chave em minúsculas, e
  com duas chaves, a base antes da expressão (`fidelidade_wos_eb2.csv`,
  `sensibilidade_wos.toml`).

O nome de cada arquivo de entrada e de saída SHALL vir do `config.toml`: o das saídas
regeneráveis, de `[saidas]`; o do juízo do pesquisador sobre os resultados, de `[analise]`.

#### Scenario: Saída por expressão
- **WHEN** `conferencia fidelidade wos EB2` confere a EB2 na WoS
- **THEN** a saída gravada se chama `fidelidade_wos_eb2.csv`

#### Scenario: Planilha de validação
- **WHEN** a configuração é a do projeto
- **THEN** o arquivo de decisões se chama `validacao_terminologica.toml` e o resultado
  técnico se chama `consultas_terminologicas.json`

#### Scenario: Ação nominal recusada
- **WHEN** se tenta registrar um comando cuja ação é substantivo, como a sonda do grupo
  `termos`
- **THEN** o nome canônico é `termos sondar`, e o substantivo não é aceito como comando

#### Scenario: Arquivo de sensibilidade
- **WHEN** `conferencia sensibilidade wos` grava a amostra da WoS
- **THEN** o arquivo se chama `sensibilidade_wos.toml` e o nome vem de `[analise]
  sensibilidade`

#### Scenario: Saídas da sensibilidade
- **WHEN** `conferencia sensibilidade wos` roda
- **THEN** a visão de leitura se chama `leitura_sensibilidade_wos.md` e a perda
  `perda_wos.csv`, com os nomes de `[saidas] leitura_sensibilidade` e `[saidas] perda`

### Requirement: Pasta de análise na configuração
`[analise] pasta` SHALL apontar a pasta versionada do juízo do pesquisador sobre os
resultados, e `[analise] sensibilidade` o nome do arquivo de sensibilidade por base, dentro
dela. A configuração MUST reprovar com CONFIGURACAO quando `[analise] pasta` fica dentro de
`[dados] temporarios` ou é ignorada pelo `.gitignore` da raiz.

#### Scenario: Configuração do projeto
- **WHEN** a configuração do projeto é lida
- **THEN** `[analise] sensibilidade` da Scopus resolve `analise/sensibilidade_scopus.toml`

#### Scenario: Juízo nos temporários
- **WHEN** `[analise] pasta = "tmp/analise"` e `[dados] temporarios = "tmp"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[analise] pasta` e dizendo que
  o juízo do pesquisador é versionado
