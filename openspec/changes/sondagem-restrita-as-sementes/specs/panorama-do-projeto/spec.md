## MODIFIED Requirements

### Requirement: Visualizações declaradas
`projeto panorama` SHALL oferecer `--mapa`, `--etapas`, `--fluxo`, `--resumo`, `--falhas` e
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
- **WHEN** se executa `projeto panorama --mapa`
- **THEN** a saída mostra o encadeamento FCT → CT → STR → engine → adaptador → EB →
  procedimento → execução, com `ok`, `defasado`, `ausente` ou `não medido` por componente

#### Scenario: Mapa com reprovação de uma base
- **WHEN** a verificação `documento_coerente` reprova só pela pasta da ERIC e se executa
  `projeto panorama --mapa`
- **THEN** o adaptador aparece `defasado`, e o controle terminológico e as strings não
  aparecem `defasado` por essa reprovação

#### Scenario: Etapas
- **WHEN** se executa `projeto panorama --etapas`
- **THEN** a saída mostra os módulos e etapas com a evidência de cada um, e não uma porcentagem
  de conclusão

#### Scenario: Fluxo
- **WHEN** há execuções da WoS e da Scopus e não há seleção registrada
- **THEN** a saída mostra os identificados e únicos por base e marca a triagem como `não
  registrada neste repositório`, sem inventar incluídos

#### Scenario: Resumo
- **WHEN** faltam vinte saídas de fidelidade e se executa `projeto panorama --resumo`
- **THEN** a chave `saidas.fidelidade` aparece numa linha com a contagem por estado, e o juízo
  ausente de `analise.sensibilidade` aparece um por um

#### Scenario: Falhas
- **WHEN** a recuperação das sementes está defasada e há duas conferências reprovadas
- **THEN** `projeto panorama --falhas` mostra a recuperação das sementes, as duas conferências, as pendências
  e o próximo passo, e não lista artefato presente nem saída regenerável ausente

#### Scenario: JSON
- **WHEN** se executa `projeto panorama --json`
- **THEN** a saída traz etapa, artefatos, execuções, métricas, pendências e próximo passo em JSON

### Requirement: Próximo passo proposto
O panorama SHALL propor o próximo passo a partir da etapa inferida e das pendências abertas, e
MUST declarar que a proposta é sugestão, não decisão. Quando a etapa for indeterminada, o
comando MUST listar as alternativas e não escolher.

#### Scenario: Proposta com etapa
- **WHEN** a etapa é M3/E2 e há pendência de recuperação das sementes
- **THEN** o próximo passo proposto inclui refazer o teste de recuperação das sementes, marcado como sugestão

#### Scenario: Etapa indeterminada
- **WHEN** a etapa é `indeterminada`
- **THEN** o comando lista as alternativas, sem escolher uma
