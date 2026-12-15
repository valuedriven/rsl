# panorama-do-projeto Specification

## Purpose

Produzir, num comando único e somente leitura, a visão geral do estado do projeto — etapa,
artefatos, execuções, métricas e pendências — sem exigir a execução encadeada de
conferências.

## Requirements

### Requirement: Visão geral em comando único
`projeto mostrar` SHALL imprimir, numa só execução, o estado do projeto: etapa corrente com
a evidência, artefatos presentes e ausentes, execuções registradas, métricas medidas e não
medidas, pendências dos artefatos e o próximo passo proposto. As
execuções contadas, listadas e exportadas em qualquer view SHALL ser só as da versão ativa de
cada par base e expressão; execuções vencidas e expurgadas MUST NOT ser contadas como execução
registrada. O comando MUST NOT exigir que o pesquisador execute outra conferência antes; MUST
NOT gravar arquivo. As sementes SHALL ser lidas pela regra de `acesso-ao-zotero`: a coleção
viva do Zotero, pela via de `[zotero] acesso`, por padrão, ou o instantâneo de
`[temporarios] zotero` com `--copia`. As cópias de execução MUST NOT ser conferidas nem
baixadas.

#### Scenario: Estado com todos os artefatos
- **WHEN** se executa `projeto mostrar` com protocolo, procedimentos, execuções e amostras presentes
- **THEN** a saída traz etapa, artefatos, execuções, métricas, pendências e próximo passo, e não grava arquivo

#### Scenario: Estado mínimo
- **WHEN** só existem `config.toml` e o protocolo
- **THEN** a saída mostra os artefatos ausentes como `ausente`, as métricas como `não medido`, e a visão geral continua

#### Scenario: Sem cadeia
- **WHEN** o pesquisador quer saber o estado
- **THEN** `projeto mostrar` basta; nenhuma outra conferência precisa ser executada antes

#### Scenario: Execuções vencidas fora da contagem
- **WHEN** um par tem uma execução vencida e uma ativa
- **THEN** as execuções da visão geral são só a ativa, e a vencida não entra na contagem

#### Scenario: JSON só com ativas
- **WHEN** se executa `projeto mostrar --json` com execuções vencidas no registro
- **THEN** a lista de execuções do JSON traz só as ativas

#### Scenario: Sementes vivas por padrão
- **WHEN** se executa `projeto mostrar` sem `--copia` e sem instantâneo no disco
- **THEN** o comando lê a coleção viva, calcula e termina sem criar `[temporarios] zotero`

#### Scenario: Instantâneo com --copia
- **WHEN** se executa `projeto mostrar --copia` com o instantâneo presente e o Zotero desligado
- **THEN** o comando lê o instantâneo, sem acesso à rede, e informa a via e a data e hora da
  cópia

### Requirement: Identificados iguais aos de corpus contar
Os identificados, as duplicatas e os únicos por base que o panorama e a métrica de contagens
da busca exibem SHALL ser os de `corpus contar` para o mesmo registro: a soma de
`registros_lidos` das execuções ativas da executada, e não o retorno declarado de cada
execução.

#### Scenario: Exportação em lotes
- **WHEN** a executada da WoS tem cinco lotes ativos com retorno 4 798 cada e registros lidos
  que somam 4 798
- **THEN** o panorama mostra 4 798 identificados na WoS, o mesmo número de `corpus contar`

#### Scenario: Autoteste da contagem
- **WHEN** o autoteste registra uma execução em lotes e compara os identificados do panorama
  com os de `corpus contar`
- **THEN** o caso passa com os números iguais; com a soma do retorno de cada lote, o caso falha

### Requirement: Degradação graciosa
Artefato ausente ou ilegível SHALL ser relatado como `ausente`/`ilegível`, com a consequência,
e MUST NOT interromper a visão geral. Só `config.toml` inválido e protocolo ilegível — que
impedem a leitura do projeto — MAY terminar com o código correspondente. O comando SHALL
imprimir a visão inteira e terminar com o código mais grave das verificações que executou:
incoerência de documento ou dado é REPROVADO; ausência de artefato não é falha.

#### Scenario: Exportação ausente
- **WHEN** uma execução está registrada e a exportação correspondente não está no cache
- **THEN** a linha da execução sai como `cache ausente` e a visão geral continua

#### Scenario: Rubrica ausente
- **WHEN** o arquivo de `[gestao] avaliacao` não existe
- **THEN** a avaliação por rubrica sai como `não configurada` e a visão geral continua

#### Scenario: Configuração inválida
- **WHEN** `config.toml` está inválido
- **THEN** o comando termina com CONFIGURACAO, e nenhuma outra saída é produzida

### Requirement: Etapa inferida com evidência
A etapa SHALL ser inferida do artefato mais avançado presente e MUST ser impressa com a
evidência que a sustenta. A inferência MUST NOT ser apresentada como decisão do pesquisador;
quando a evidência for ambígua, a etapa sai como `indeterminada` e o comando lista as
evidências conflitantes.

#### Scenario: Execução registrada
- **WHEN** há execução registrada e não há seleção
- **THEN** a etapa é a de localização dos estudos (M3/E2), com a execução como evidência

#### Scenario: Evidência conflitante
- **WHEN** há artefato de extração e não há artefato de seleção
- **THEN** a etapa sai como `indeterminada`, com as duas evidências listadas

#### Scenario: Etapa não representada
- **WHEN** a etapa alcançada é a seleção ou a extração, que não têm artefato neste repositório
- **THEN** o comando declara que a etapa não é representada aqui e remete ao IO 2, sem inventar contagem

### Requirement: Visualizações declaradas
`projeto mostrar` SHALL oferecer `--mapa`, `--etapas`, `--fluxo`, `--resumo`, `--falhas` e
`--json`, e cada view MUST ser somente leitura. `--mapa` mostra o encadeamento fonte → saída
com o estado de cada componente, atribuindo a reprovação de uma verificação como a cascata: ao
componente que ela nomeia e aos lados só da aresta que ele toca, e a reprovação que não nomeia
componente deixa os lados das arestas da verificação como `não medido`, nunca `ok`; `--etapas` mostra os módulos e etapas com a evidência;
`--fluxo` mostra as contagens disponíveis do fluxo de identificação e triagem, marcando o que
não é registrado neste repositório; `--resumo` mostra as mesmas seções da visão geral, com
os artefatos agrupados por chave e estado numa linha por grupo, e lista um por um só o
artefato ausente que não é saída regenerável; `--falhas` mostra só o que exige ação: artefato
ausente que não é saída regenerável, métrica defasada, conferência reprovada, pendências e
próximo passo. `--resumo` e `--falhas` MUST NOT omitir pendência, conferência reprovada nem
métrica defasada da visão geral. `--json` MUST conter as mesmas informações da visão geral em
estrutura legível por máquina.

#### Scenario: Mapa
- **WHEN** se executa `projeto mostrar --mapa`
- **THEN** a saída mostra o encadeamento FCT → QT → STR → engine → adaptador → EB →
  procedimento → execução, com `ok`, `defasado`, `ausente` ou `não medido` por componente

#### Scenario: Mapa com reprovação de uma base
- **WHEN** a verificação `documento_coerente` reprova só pela pasta da ERIC e se executa
  `projeto mostrar --mapa`
- **THEN** o adaptador aparece `defasado`, e o controle terminológico e as strings não
  aparecem `defasado` por essa reprovação

#### Scenario: Etapas
- **WHEN** se executa `projeto mostrar --etapas`
- **THEN** a saída mostra os módulos e etapas com a evidência de cada um, e não uma porcentagem
  de conclusão

#### Scenario: Fluxo
- **WHEN** há execuções da WoS e da Scopus e não há seleção registrada
- **THEN** a saída mostra os identificados e únicos por base e marca a triagem como `não
  registrada neste repositório`, sem inventar incluídos

#### Scenario: Resumo
- **WHEN** faltam vinte saídas de fidelidade e se executa `projeto mostrar --resumo`
- **THEN** a chave `saidas.fidelidade` aparece numa linha com a contagem por estado, e o juízo
  ausente de `analise.sensibilidade` aparece um por um

#### Scenario: Falhas
- **WHEN** a recuperação das sementes está defasada e há duas conferências reprovadas
- **THEN** `projeto mostrar --falhas` mostra a recuperação das sementes, as duas conferências, as pendências
  e o próximo passo, e não lista artefato presente nem saída regenerável ausente

#### Scenario: JSON
- **WHEN** se executa `projeto mostrar --json`
- **THEN** a saída traz etapa, artefatos, execuções, métricas, pendências e próximo passo em JSON

### Requirement: Próximo passo proposto
O panorama SHALL propor o próximo passo a partir da etapa inferida e das pendências dos
artefatos, e MUST declarar que a proposta é sugestão, não decisão. Quando a etapa for
indeterminada, o comando MUST listar as alternativas e não escolher.

#### Scenario: Proposta com etapa
- **WHEN** a etapa é M3/E2 e há pendência de recuperação das sementes
- **THEN** o próximo passo proposto inclui refazer o teste de recuperação das sementes, marcado como sugestão

#### Scenario: Etapa indeterminada
- **WHEN** a etapa é `indeterminada`
- **THEN** o comando lista as alternativas, sem escolher uma

### Requirement: Sem juízo
O panorama MUST NOT produzir nota, índice ou parecer. Ele MAY mostrar as métricas medidas e
remeter ao dossiê, mas a consistência pela rubrica é de `projeto avaliar`, e o panorama MUST
declarar o que não mede.

#### Scenario: Sem nota
- **WHEN** a rubrica existe e o índice pode ser calculado
- **THEN** o panorama remete a `projeto avaliar` e não apresenta o índice como nota do projeto

#### Scenario: O que não mede
- **WHEN** a seleção e a extração não têm artefato no repositório
- **THEN** o panorama declara que não as mede e remete ao IO 2

### Requirement: Nenhum artefato fica invisível
A lista de artefatos SHALL ser derivada das chaves de `[protocolo]`, `[gestao]` (e `[gestao.plano]`), `[execucao]`,
`[temporarios]` e `[saidas]`, com os templates expandidos. Chave nova MUST aparecer no panorama ou ser
declarada como não exibida, com a razão. O autoteste MUST acrescentar uma chave e exigir que o
panorama a relacione ou reprove.

#### Scenario: Chave nova
- **WHEN** uma chave nova entra em `[protocolo]` e o panorama não a exibe
- **THEN** o autoteste reprova, e o pesquisador a inclui ou declara a razão de não exibir

#### Scenario: Template expandido
- **WHEN** `[execucao] buscas` traz `{sigla}`
- **THEN** o panorama lista, por base da tabela do protocolo, os cinco arquivos da pasta
  da base

### Requirement: Autoteste do panorama
Cada view e cada regra de degradação SHALL ter caso de autoteste que injeta o defeito e exige
o resultado esperado; com a regra desligada, o caso MUST falhar. O autoteste MUST provar que
o comando não grava arquivo e não chama subprocesso; com `--copia`, MUST provar que não
acessa a rede, e sem `--copia`, com o cliente do Zotero simulado, MUST provar que lê a
coleção viva sem criar o instantâneo.

#### Scenario: Estado mínimo no autoteste
- **WHEN** o autoteste remove os registros e as amostras
- **THEN** o panorama continua e lista o que falta; com a degradação desligada, o caso falha

#### Scenario: Sem escrita
- **WHEN** o autoteste intercepta a escrita em disco
- **THEN** nenhum arquivo é gravado pelo panorama, e o caso passa só quando a interceptação
  está ligada

#### Scenario: Sem rede nem subprocesso
- **WHEN** o autoteste bloqueia `urllib` e `subprocess` e executa o panorama com `--copia`
- **THEN** o panorama termina normalmente, e o caso falha se qualquer um for chamado

#### Scenario: Leitura viva padrão no autoteste
- **WHEN** o autoteste executa o panorama sem `--copia`, com o cliente do Zotero simulado
- **THEN** o panorama lê a coleção viva, relata a origem e não cria o instantâneo

### Requirement: Só pendências dos artefatos
O panorama SHALL mostrar as pendências dos artefatos, derivadas por `pendencias mostrar`, com
a origem, e MUST NOT ler arquivo de pendências registradas nem exibir identificador `PDnn`,
inclusive em `--json`.

#### Scenario: Lista única
- **WHEN** se executa `projeto mostrar` com pendências de artefato
- **THEN** a saída mostra uma só lista de pendências, com a origem `pendencias mostrar`, sem
  seção de pendências registradas

#### Scenario: JSON sem registradas
- **WHEN** se executa `projeto mostrar --json`
- **THEN** o JSON traz as pendências dos artefatos e nenhum campo de pendências registradas

### Requirement: Pendências vazias declaradas
Sem pendência nos artefatos, a seção de pendências do panorama SHALL dizer que nenhuma
pendência foi encontrada, com a origem, e MUST NOT exibir o estado do artefato no lugar da
lista.

#### Scenario: Nenhuma pendência
- **WHEN** se executa `projeto mostrar` e `projeto mostrar --pendencias` não encontra pendência
- **THEN** a seção de pendências diz que não há pendência, e a palavra `presente` não aparece
  nela
