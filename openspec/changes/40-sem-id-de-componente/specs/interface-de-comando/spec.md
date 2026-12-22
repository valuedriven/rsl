## MODIFIED Requirements


### Requirement: Lista fechada de placeholders
Todo placeholder exibido pela ajuda, de posicional ou de valor de opção, SHALL ser um desta
lista: `BASE`, `EXPRESSAO`, `SNDn`, `FACETA`, `FCTn`, `IDIOMA`, `TERMO`, `COMPONENTE`, `ID`,
`ARQUIVO`, `MANIFESTO`, `RETORNO`, `NIVEL`, `CONSULTA`, `LEITURA`, `DATA_HORA`, `TEXTO`,
`CHAVE`, `CAMPO=VALOR`, `BIBLIOTECA` e `CAMPOS`. `BASE` designa só base de busca, e `SIGLA`
não é placeholder. Placeholder novo exige incluí-lo nesta lista e no parser.

#### Scenario: Base de busca
- **WHEN** se executa `python3 -m rsl buscas gerar -h`
- **THEN** a sinopse mostra `BASE` como alvo opcional, e não `SIGLA`

#### Scenario: Mesmo valor, mesmo placeholder
- **WHEN** se compara a ajuda de `buscas obter` com a de `corpus complementar`
- **THEN** as duas mostram `--execucao ID`


### Requirement: Retorno e exportação por consulta
Quando o subcomando recebe consultas declaradas, a opção que se refere a uma delas SHALL ser
repetível e trazer o identificador da consulta antes do valor (`--retorno CONSULTA RETORNO`,
`--retorno NIVEL RETORNO`), uma vez por consulta declarada. Na sondagem, a exportação SHALL
ser um único arquivo (`--exportacao ARQUIVO`).

#### Scenario: Retorno por consulta na sondagem
- **WHEN** se executa `buscas sondar --base wos --sondagem SNDn --retorno 1 1 --retorno 2 15
  --retorno 3 0 --data-hora 2026-12-10T10:00 --gravar`
- **THEN** cada retorno é registrado para a consulta indicada, na ordem declarada


### Requirement: Escrita só com --gravar
Todo subcomando que grava em arquivo de `[protocolo]`, `[gestao]` ou `[execucao]`, ou no
Zotero, SHALL aceitar `--gravar` e, sem ele, MUST NOT gravar: mostra o que gravaria e termina
com o código de sucesso. Saída regenerável de `[saidas]` e cache de `[temporarios]` não
exigem `--gravar`.

#### Scenario: Registro de sondagem sem --gravar
- **WHEN** se executa `buscas sondar --base wos --sondagem SNDn --retorno 1 40
  --data-hora 2026-12-10T10:00`
- **THEN** a saída mostra o registro que seria gravado, e as sondagens da pasta `wos` não
  mudam

#### Scenario: Importação sem --gravar
- **WHEN** se executa `buscas importar` com todos os dados válidos e sem `--gravar`
- **THEN** a saída mostra a coleção e a entrada que seriam criadas, e o Zotero e o registro
  das execuções não mudam

#### Scenario: Início da base sem --gravar
- **WHEN** se executa `buscas iniciar --base nova` sem `--gravar`
- **THEN** a saída lista os arquivos que seriam criados, e nenhuma pasta é criada


### Requirement: Ponto de entrada único dos comandos
Toda operação SHALL ser executada por `python3 -m rsl <subcomando>`, a partir da raiz do
projeto. Os subcomandos canônicos SHALL ser os de “Comandos canônicos por entidade”, na forma
`<componente> <verbo> [opções]`, e a ajuda do topo SHALL agrupá-los pela entidade do
componente.

#### Scenario: Ajuda
- **WHEN** se executa `python3 -m rsl` sem subcomando
- **THEN** a ajuda lista os componentes canônicos agrupados por entidade, inclusive `buscas`,
  `corpus` e `projeto`, e a saída tem o código USO

#### Scenario: Ajuda do subcomando de geração
- **WHEN** se executa `python3 -m rsl expressoes gerar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado

#### Scenario: Ajuda da geração dos procedimentos
- **WHEN** se executa `python3 -m rsl buscas gerar -h`
- **THEN** a ajuda mostra a base opcional e a opção `--gravar`. Diz também que, sem a
  base, o comando age sobre todas as bases, que, sem `--gravar`, nada é gravado, e que o
  procedimento é saída e se edita pela fonte

#### Scenario: Ajuda do início da fonte
- **WHEN** se executa `python3 -m rsl buscas iniciar -h`
- **THEN** a ajuda diz que o comando cria a fonte de uma base já registrada no protocolo, com
  os campos não deriváveis marcados `PENDENTE`, e que não sobrescreve fonte existente

#### Scenario: Ajuda do registro da execução
- **WHEN** se executa `python3 -m rsl buscas importar -h`
- **THEN** a ajuda mostra `--retorno`, `--data-hora` e `--filtro`, e diz que a execução é
  importada para a coleção do Zotero

#### Scenario: Ajuda da reobtenção da exportação
- **WHEN** se executa `python3 -m rsl buscas obter -h`
- **THEN** a ajuda diz que a exportação é reobtida da coleção da execução e gravada no cache

#### Scenario: Ajuda da deduplicação
- **WHEN** se executa `python3 -m rsl corpus deduplicar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é movido nem gravado

#### Scenario: Ajuda das ações da derivação
- **WHEN** se executa `python3 -m rsl expressoes contar -h`, `python3 -m rsl corpus derivar -h`
  ou `python3 -m rsl corpus filtrar -h`
- **THEN** a ajuda nomeia o arquivo que a ação grava e remete às outras duas

#### Scenario: Script fora do pacote não é ponto de entrada
- **WHEN** se procura script de comando diretamente em `src/`, fora do pacote `rsl`
- **THEN** nenhum existe, e nenhum documento do projeto cita script de `src/` como comando

#### Scenario: Sincronização só lê arquivo de chave da configuração
- **WHEN** se executa `python3 -m rsl sementes sincronizar`
- **THEN** o comando só lê e grava arquivo que seja chave da configuração, e nenhum documento
  do projeto cita como comando a reconciliação de arquivo fora delas

#### Scenario: Ajuda da sincronização das sementes
- **WHEN** se executa `python3 -m rsl sementes sincronizar -h`
- **THEN** a ajuda mostra as opções `--gravar` e `--arquivo`, diz que o arquivo de sementes
  comanda a coleção e que, sem `--gravar`, nada é gravado no Zotero nem na cópia, e nomeia as
  etapas encadeadas

#### Scenario: Catálogo no ponto de entrada
- **WHEN** se executa `python3 -m rsl projeto gerar --catalogo -h`
- **THEN** a ajuda descreve a geração do catálogo e a saída não tem código de erro

#### Scenario: Comando canônico agrupado
- **WHEN** se executa `python3 -m rsl indicadores medir --recuperacao`
- **THEN** a operação mede a recuperação das sementes

#### Scenario: Ensaio seco sem planilha
- **WHEN** se executa `python3 -m rsl termos ensaiar`
- **THEN** o ensaio seco é impresso e nenhum arquivo é gravado

#### Scenario: Subcomando fora da lista de sementes
- **WHEN** se executa `python3 -m rsl sementes inexistente`
- **THEN** a saída tem o código USO, nada é consultado nem gravado, e nenhum documento do
  projeto cita o subcomando como comando

#### Scenario: Ajuda da avaliação
- **WHEN** se executa `python3 -m rsl projeto avaliar -h`
- **THEN** a ajuda mostra `--detalhado`, `--json` e `--secao`, e diz que o comando não grava
  arquivo

#### Scenario: Ajuda do panorama
- **WHEN** se executa `python3 -m rsl projeto mostrar -h`
- **THEN** a ajuda mostra `--mapa`, `--etapas`, `--fluxo`, `--json` e `--copia`, e diz que o
  comando não grava arquivo e lê as sementes do Zotero vivo, ou do instantâneo com `--copia`

#### Scenario: Panorama canônico
- **WHEN** se executa `python3 -m rsl projeto mostrar`
- **THEN** a saída traz a etapa, os artefatos, as execuções, as métricas, as pendências e o
  próximo passo, sem exigir outra conferência

#### Scenario: Impacto canônico
- **WHEN** se executa `python3 -m rsl projeto mostrar --dependencias --componente QTn`
- **THEN** a saída lista os dependentes do componente, com a ação de cada aresta

#### Scenario: Cascata canônica
- **WHEN** se executa `python3 -m rsl projeto validar --dependencias`
- **THEN** a saída relata o estado de cada aresta do grafo

#### Scenario: Subcomando fora da lista de termos
- **WHEN** se executa `python3 -m rsl termos inexistente`
- **THEN** a saída tem o código USO, nada é consultado nem gravado, e nenhum documento do
  projeto cita o subcomando como comando

#### Scenario: Ajuda do controle terminológico
- **WHEN** se executa `python3 -m rsl termos validar -h`
- **THEN** a ajuda mostra `--gravar` e `--listar`, não pede base, diz que sem `--gravar`
  nada é gravado e a consulta fica restrita às células pendentes de idioma, e descreve as
  ações do `--gravar` sobre a célula pendente, as duplicatas, a adoção, a substituição, a
  mudança de linha e as STRs

#### Scenario: Ajuda do controle terminológico
- **WHEN** se executa `python3 -m rsl termos -h`
- **THEN** a ajuda lista `validar`, `padronizar`, `buscar` e `sugerir`

#### Scenario: Ajuda da atualização
- **WHEN** se executa `python3 -m rsl projeto atualizar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado, e que só as
  ações `regenerar` com comando declarado são executadas

#### Scenario: Padronização na ajuda
- **WHEN** se executa `python3 -m rsl termos padronizar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado e nenhuma
  requisição é feita
