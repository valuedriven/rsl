# cache-local Specification

## Purpose
Leitura dos dados dos estudos (sementes, cópias de execução e metadados) a partir da pasta
de temporários, escolhida na configuração, com cada cópia conferida pela versão da biblioteca
do Zotero quando ele responde, renovada quando obsoleta e usada sem conferência só quando ele
não responde.

## Requirements

### Requirement: Modo de cache local na configuração
A chave `[temporarios] usar_cache` SHALL ser booleana, com padrão falso quando ausente. Valor
não booleano MUST reprovar com CONFIGURACAO, nomeando a chave. Verdadeira, todo subcomando que
lê sementes SHALL partir do instantâneo de `[temporarios] zotero`, e todo subcomando que lê
exportações de execução, das cópias de `[temporarios] execucoes`, pela exigência "Cópia
local conferida e renovada". Falsa, a leitura SHALL seguir as exigências de
`acesso-ao-zotero` e `metadados-das-sementes` sem mudança. `projeto mostrar --configuracao`
SHALL exibir o valor e a origem.

#### Scenario: Chave ausente
- **WHEN** o `config.toml` não declara `[temporarios] usar_cache`
- **THEN** os subcomandos leem as sementes vivas e conferem as cópias de execução como hoje

#### Scenario: Valor inválido
- **WHEN** `[temporarios] usar_cache = "sim"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[temporarios] usar_cache`

### Requirement: Cópia local conferida e renovada
No modo cache, antes de calcular, o subcomando SHALL conferir com o Zotero cada cópia que lê
(o instantâneo das sementes e cada cópia de execução) pelo marcador gravado com ela, pela regra
de desatualização do marcador de `acesso-ao-zotero`. A cópia igual SHALL ser usada sem
download. A cópia divergente ou ausente SHALL ser baixada de novo antes do cálculo: a de
execução, pelo download das cópias de execução; o instantâneo, pela etapa de cópia de
`sementes sincronizar`, sem as etapas encadeadas a ela. O subcomando MUST NOT calcular sobre
cópia que a conferência apontou divergente: falhando o download, sai sem calcular, com a cópia
e o marcador anteriores intactos.

#### Scenario: Instantâneo obsoleto renovado
- **WHEN** um item da coleção de sementes mudou no Zotero e se executa `protocolo validar
  --sementes` no modo cache
- **THEN** o instantâneo e o marcador são regravados antes do cálculo, que usa o título atual,
  e o relato diz que a cópia foi renovada e por quê

#### Scenario: Cópia de execução atual
- **WHEN** a versão da biblioteca não mudou desde a verificação marcada
- **THEN** a cópia é usada sem download e o marcador registra a nova verificação

#### Scenario: Cópia ausente com Zotero disponível
- **WHEN** a cópia de uma execução não existe e o Zotero responde
- **THEN** a cópia é baixada, com o marcador, antes do cálculo

#### Scenario: Download da renovação falha
- **WHEN** a conferência aponta a cópia divergente e o download é interrompido
- **THEN** o subcomando sai sem calcular, e a cópia e o marcador anteriores ficam intactos

### Requirement: Cópia local sem Zotero
No modo cache, sem resposta do Zotero, o subcomando SHALL calcular sobre o instantâneo das
sementes presente e relatá-lo não verificado, com a data da última verificação; MUST NOT tentar
de novo e MUST NOT sair com FONTE_EXTERNA por isso. O instantâneo ausente sem resposta do
Zotero MUST sair com DADOS, nomeando o arquivo e `sementes sincronizar --gravar`. As cópias de
execução, presentes ou ausentes, seguem em qualquer modo a exigência "Análises leem a cópia
conferida com o Zotero" de `acesso-ao-zotero`: a presente é usada não verificada e a ausente é
defasagem, nunca DADOS. `--copia` fora do modo cache continua sem acesso à rede e sem
conferência.

#### Scenario: Zotero indisponível
- **WHEN** o Zotero não responde e se executa uma análise no modo cache com as cópias presentes
- **THEN** a análise termina com o seu código normal e relata as cópias como não verificadas,
  com a data da última verificação

#### Scenario: Zotero indisponível sem cópia
- **WHEN** o Zotero não responde e o instantâneo das sementes de que o subcomando precisa não
  existe
- **THEN** o subcomando sai com DADOS, nomeando o arquivo e o comando que o grava

#### Scenario: Zotero indisponível sem cópia de execução
- **WHEN** o Zotero não responde e a cópia de uma execução lida não existe, no modo cache
- **THEN** o subcomando prossegue com as cópias presentes e registra a cópia ausente como
  defasagem, nomeando a execução e `buscas obter`, sem sair com DADOS

### Requirement: Data da consulta nos metadados
Cada resposta da OpenAlex e do Crossref gravada em `[temporarios] metadados` SHALL guardar a
data e hora da consulta, e as leituras SHALL continuar a aceitar a resposta gravada antes desta
exigência, tratando a data como desconhecida. A resposta gravada SHALL ser lida antes de
qualquer consulta, com `usar_cache` verdadeira ou falsa, e MUST NOT ser tida como obsoleta:
renová-la é apagar a resposta e consultar de novo pelo comando que a grava.

#### Scenario: Resposta nova
- **WHEN** `sementes sincronizar --gravar` grava a resposta da OpenAlex de um DOI
- **THEN** a resposta gravada traz a data e hora da consulta

#### Scenario: Resposta anterior
- **WHEN** a resposta gravada não traz data
- **THEN** a leitura a aceita e a relata com data desconhecida

#### Scenario: Resposta antiga no modo padrão
- **WHEN** a resposta da OpenAlex de um DOI foi gravada há um ano e `usar_cache` é falsa
- **THEN** a leitura usa a resposta gravada, sem requisição, e não a relata obsoleta

### Requirement: Estado do cache no panorama
`projeto mostrar` SHALL listar, sem acessar o Zotero, as cópias usadas sem verificação — o
instantâneo das sementes no modo cache e as cópias de execução em qualquer modo —, com a data
da última verificação e o comando que as renova; `--falhas` SHALL incluí-las.

#### Scenario: Não verificada no panorama
- **WHEN** a última leitura do instantâneo no modo cache foi feita sem resposta do Zotero
- **THEN** `projeto mostrar --falhas` lista o instantâneo como não verificado, com a data da
  última verificação e `sementes sincronizar --gravar`

### Requirement: Acesso único aos caches
A leitura e a gravação do instantâneo das sementes, das cópias de execução e das respostas de
metadados SHALL passar por um só ponto do código, que resolve o caminho a partir de
`[temporarios]` e o modo a partir de `usar_cache`. O autoteste SHALL reprovar, nomeando o
arquivo e a linha, todo acesso a esses caminhos fora desse ponto, e o caso MUST falhar com a
conferência desligada.

#### Scenario: Leitura direta reintroduzida
- **WHEN** um módulo fora do ponto único lê o caminho de `[temporarios] zotero`,
  `[temporarios] execucoes` ou `[temporarios] metadados`
- **THEN** o autoteste reprova, nomeando o módulo e a linha

### Requirement: Autoteste pelo caminho do cache
O contexto-base do autoteste SHALL ler os dados sintéticos pelo mesmo ponto de acesso dos
comandos, com `usar_cache` verdadeira sobre a pasta de temporários do autoteste e com o Zotero
simulado em memória, de modo que o caminho de leitura provado seja o da pesquisa.

#### Scenario: Base do autoteste em modo cache
- **WHEN** se executa `python3 -m rsl projeto validar --autoteste`
- **THEN** as sementes, as cópias de execução e os metadados dos casos são lidos pelo ponto
  único em modo cache, sem rede e sem arquivo da pasta de temporários do projeto
