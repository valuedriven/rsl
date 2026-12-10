## MODIFIED Requirements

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

## REMOVED Requirements

### Requirement: Pendências dos artefatos e pendências registradas
**Reason**: o registro manual de pendências foi retirado; o panorama mostra só as pendências
dos artefatos, calculadas por `pendencias mostrar`.
**Migration**: nenhuma; as pendências dos artefatos continuam em `projeto mostrar` e em
`pendencias mostrar`, com a origem.

## ADDED Requirements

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
