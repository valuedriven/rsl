## ADDED Requirements

### Requirement: Pasta de análise na configuração
`[analise] pasta` SHALL apontar a pasta versionada do juízo do pesquisador sobre os
resultados, e `[analise] sensibilidade` o nome do arquivo de sensibilidade por base, dentro
dela. A configuração MUST reprovar com CONFIGURACAO quando `[analise] pasta` fica dentro de
`[dados] temporarios` ou é ignorada pelo `.gitignore` da raiz.

#### Scenario: Configuração do projeto
- **WHEN** a configuração do projeto é lida
- **THEN** `[analise] sensibilidade` da Scopus resolve `analise/sensibilidade_scopus.csv`

#### Scenario: Juízo nos temporários
- **WHEN** `[analise] pasta = "tmp/analise"` e `[dados] temporarios = "tmp"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[analise] pasta` e dizendo que
  o juízo do pesquisador é versionado

### Requirement: Chaves retiradas pela reorganização dos arquivos
As chaves `[saidas] sensibilidade` e `[dados] evidencia` MUST reprovar com CONFIGURACAO. A
mensagem da primeira MUST nomear `[analise] sensibilidade`; a da segunda MUST dizer que a
evidência dos termos fica no resultado técnico e que a sondagem não tem arquivo de evidência
versionado.

#### Scenario: Sensibilidade na seção antiga
- **WHEN** o `config.toml` traz `[saidas] sensibilidade`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem nomeia
  `[analise] sensibilidade`

#### Scenario: Pasta de evidência
- **WHEN** o `config.toml` traz `[dados] evidencia`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem diz
  onde fica cada evidência

### Requirement: Pasta dos registros fechada
`dados conferir` MUST reprovar todo arquivo ou pasta sob `[dados] pasta` que não seja o
caminho de uma chave de `[dados]` nem um dos arquivos de `[dados] reservados`. A reprovação
SHALL nomear o caminho. Nenhum subcomando SHALL gravar sob `[dados] pasta` arquivo que não
seja o de uma dessas chaves.

#### Scenario: Leitura de apoio em data/
- **WHEN** existe `data/leitura_sensibilidade_wos.md`
- **THEN** `dados conferir` reprova, nomeando o arquivo

#### Scenario: Transcrição de sondagem em data/
- **WHEN** existe `data/evidencia/sondagens/eric/SD1_2026-11-26T1201.md`
- **THEN** `dados conferir` reprova, nomeando o caminho

#### Scenario: Arquivos reservados
- **WHEN** `data/` contém só `historico.md`, `pendencias.json` e os arquivos das chaves de
  `[dados]`
- **THEN** essa dimensão não reprova

#### Scenario: Conferência desligada
- **WHEN** a reprovação de arquivo fora das chaves é desligada no autoteste
- **THEN** o caso da leitura de apoio em `data/` falha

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
  `sensibilidade_wos.csv`).

O nome de cada arquivo de entrada e de saída SHALL vir do `config.toml`: o das saídas
regeneráveis, de `[saidas]`; o do juízo do pesquisador sobre os resultados, de `[analise]`.

#### Scenario: Saída por expressão
- **WHEN** `conferencia fidelidade wos EB2` confere a EB2 na WoS
- **THEN** a saída gravada se chama `fidelidade_wos_eb2.csv`

#### Scenario: Planilha de validação
- **WHEN** a configuração é a do projeto
- **THEN** o arquivo de decisões se chama `validacao_terminologica.toml` e o resultado
  técnico se chama `consulta_terminologica.json`

#### Scenario: Ação nominal recusada
- **WHEN** se tenta registrar um comando cuja ação é substantivo, como a sonda do grupo
  `termos`
- **THEN** o nome canônico é `termos sondar`, e o substantivo não é aceito como comando

#### Scenario: Arquivo de sensibilidade
- **WHEN** `conferencia sensibilidade wos` grava a amostra da WoS
- **THEN** o arquivo se chama `sensibilidade_wos.csv` e o nome vem de `[analise]
  sensibilidade`
