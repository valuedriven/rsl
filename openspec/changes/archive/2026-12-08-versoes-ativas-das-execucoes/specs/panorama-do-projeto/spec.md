## MODIFIED Requirements

### Requirement: Visão geral em comando único
`projeto mostrar` SHALL imprimir, numa só execução, o estado do projeto: etapa corrente com
a evidência, artefatos presentes e ausentes, execuções registradas, métricas medidas e não
medidas, pendências dos artefatos e pendências registradas, e o próximo passo proposto. As
execuções contadas, listadas e exportadas em qualquer view SHALL ser só as da versão ativa de
cada par base e expressão; execuções vencidas e expurgadas MUST NOT ser contadas como execução
registrada. O comando MUST NOT exigir que o pesquisador execute outra conferência antes; MUST
NOT gravar arquivo; MUST NOT acessar a rede.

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
