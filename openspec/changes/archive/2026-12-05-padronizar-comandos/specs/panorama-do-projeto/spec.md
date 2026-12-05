# Spec Delta

## MODIFIED Requirements

### Requirement: Visão geral em comando único
`projeto mostrar` SHALL imprimir, numa só execução, o estado do projeto: etapa corrente com
a evidência, artefatos presentes e ausentes, execuções registradas, métricas medidas e não
medidas, pendências dos artefatos e pendências registradas, e o próximo passo proposto. O
comando MUST NOT exigir que o pesquisador execute outra conferência antes; MUST NOT gravar
arquivo; MUST NOT acessar a rede.

#### Scenario: Estado com todos os artefatos
- **WHEN** se executa `projeto mostrar` com protocolo, procedimentos, execuções e amostras presentes
- **THEN** a saída traz etapa, artefatos, execuções, métricas, pendências e próximo passo, e não grava arquivo

#### Scenario: Estado mínimo
- **WHEN** só existem `config.toml` e o protocolo
- **THEN** a saída mostra os artefatos ausentes como `ausente`, as métricas como `não medido`, e a visão geral continua

#### Scenario: Sem cadeia
- **WHEN** o pesquisador quer saber o estado
- **THEN** `projeto mostrar` basta; nenhuma outra conferência precisa ser executada antes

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
- **THEN** a saída mostra o encadeamento FCT → CT → STR → engine → adaptador → EB →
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

### Requirement: Pendências dos artefatos e pendências registradas
O panorama SHALL distinguir as pendências dos artefatos, derivadas por `pendencias mostrar`,
das pendências registradas em `data/pendencias.json`, e MUST NOT gravar nenhuma das duas.
Cada lista MUST ser apresentada com a sua origem; as registradas MUST ser identificadas pelo
`PDnn`.

#### Scenario: Duas listas
- **WHEN** há pendências de artefato e pendências registradas
- **THEN** a saída mostra as duas listas separadas, com os `PDnn` das registradas

#### Scenario: Backlog intacto
- **WHEN** o panorama é executado
- **THEN** `data/pendencias.json` permanece inalterado
