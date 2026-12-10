## MODIFIED Requirements

### Requirement: Visão geral em comando único
`projeto mostrar` SHALL imprimir, numa só execução, o estado do projeto: etapa corrente com
a evidência, artefatos presentes e ausentes, execuções registradas, métricas medidas e não
medidas, pendências dos artefatos e pendências registradas, e o próximo passo proposto. As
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
