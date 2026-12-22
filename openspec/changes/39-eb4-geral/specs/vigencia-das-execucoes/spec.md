## ADDED Requirements

### Requirement: Defasagem registrada sem interrupção
Os comandos `indicadores medir`, `indicadores diagnosticar`, `indicadores simular`,
`indicadores gerar`, `corpus deduplicar`, `corpus complementar`, `corpus derivar`,
`corpus filtrar` e `corpus contar` SHALL ler as execuções pela `Leitura` do registro, do cache
local, antes de qualquer gravação. O único acesso externo admitido antes da leitura é o da
leitura das exportações que o comando lê, pela exigência "Análises leem a cópia conferida com o
Zotero" de `acesso-ao-zotero`. Cadeia defasada MUST NOT interrompê-los: o comando SHALL
prosseguir, registrar no relato cada elo defasado — elo, base e comando que o corrige — e sair
com OK.

#### Scenario: Execução defasada na anatomia
- **WHEN** a execução de um nível da anatomia da Scopus tem texto diferente do vigente
- **THEN** `indicadores diagnosticar --recuperacao --base scopus` não pula nem recusa o nível,
  processa com o que há, registra a execução e o motivo no relato, e sai com OK

#### Scenario: Corpus sobre a geral defasada
- **WHEN** a geral da WoS está registrada com o texto de antes da mudança das STRs
- **THEN** `corpus derivar` deriva sobre a execução disponível, registra no relato a defasagem
  da WoS (a geral e a execução), grava as saídas e sai com OK

#### Scenario: Deduplicação não toca o Zotero
- **WHEN** a cadeia está defasada e se executa `corpus deduplicar --gravar`
- **THEN** o comando lê o cache local, registra as defasagens e prossegue — com `--gravar` ou
  no ensaio sem `--gravar` — sem acessar o Zotero nem exigir baixa

## MODIFIED Requirements

### Requirement: Exportação ausente é defasagem, nunca DADOS
A exportação que um comando lê e que não está no cache SHALL ser obtida do Zotero antes da
leitura, pelo ponto único de `acesso-ao-zotero`; obtida, MUST NOT figurar como defasagem. Só a
exportação que o comando precisava ler e não obteve — o Zotero não respondeu, ou o comando
roda com `--copia` — é defasagem: MUST NOT sair DADOS nem FONTE_EXTERNA por isso, e o comando
SHALL prosseguir com o que houver, nomeando o comando que a obtém com a base, a expressão e a
execução. Comando que não lê a exportação MUST NOT relatá-la como ausente.

#### Scenario: Exportação ausente na derivação
- **WHEN** a execução da geral da WoS não tem exportação no cache local e o Zotero responde
- **THEN** `corpus derivar` baixa a exportação, com o marcador, deriva sobre ela, não registra
  defasagem da obtenção e sai com OK

#### Scenario: Exportação ausente na recuperação
- **WHEN** as execuções da geral da base não têm exportação no cache local e o Zotero responde
- **THEN** `indicadores medir --recuperacao` baixa as exportações antes de ler, mede sobre
  elas e não relata exportação ausente

#### Scenario: Exportação ausente sem resposta do Zotero
- **WHEN** duas execuções lidas não têm exportação no cache e o Zotero não responde ao pedido
  da primeira
- **THEN** o comando não faz pedido para a segunda, prossegue com o que há, registra as duas
  exportações como defasagem, cada uma com `buscas obter` com a sua base, expressão e
  execução, e não sai com DADOS nem FONTE_EXTERNA por isso

#### Scenario: Exportação ausente em comando que não a lê
- **WHEN** a execução da geral da WoS não tem exportação no cache e se executa `corpus contar`
  ou `corpus deduplicar`
- **THEN** o comando não acessa o Zotero por ela e não registra defasagem de exportação
  ausente

## REMOVED Requirements

### Requirement: Defasagem registrada, nunca interrupção
**Reason**: Um cenário nomeava o papel que deixou de existir.
**Migration**: "Defasagem registrada sem interrupção".
