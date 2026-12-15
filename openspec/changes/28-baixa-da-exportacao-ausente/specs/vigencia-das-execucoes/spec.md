## MODIFIED Requirements

### Requirement: Defasagem registrada, nunca interrupção
Os comandos `indicadores medir`, `indicadores diagnosticar`, `indicadores simular`,
`indicadores gerar`, `corpus deduplicar`, `corpus complementar`, `corpus derivar`,
`corpus filtrar` e `corpus contar` SHALL ler as execuções pela `Leitura` do registro, do cache
local, antes de qualquer gravação. O único acesso externo admitido antes da leitura é a
conferência e a obtenção das cópias de execução com o Zotero, nos comandos que as conferem.
Cadeia defasada MUST NOT interrompê-los: o comando SHALL prosseguir, registrar no relato cada
elo defasado — elo, base e comando que o corrige — e sair com OK.

#### Scenario: Execução defasada na anatomia
- **WHEN** a execução de um nível da anatomia da Scopus tem texto diferente do vigente
- **THEN** `indicadores diagnosticar --recuperacao --base scopus` não pula nem recusa o nível,
  processa com o que há, registra a execução e o motivo no relato, e sai com OK

#### Scenario: Corpus sobre executada defasada
- **WHEN** a EB4 da WoS está registrada com o texto de antes da mudança das STRs
- **THEN** `corpus derivar` deriva sobre a execução disponível, registra no relato a defasagem
  da WoS (a EB4 e a execução), grava as saídas e sai com OK

#### Scenario: Deduplicação não toca o Zotero
- **WHEN** a cadeia está defasada e se executa `corpus deduplicar --gravar`
- **THEN** o comando lê o cache local, registra as defasagens e prossegue — com `--gravar` ou
  no ensaio sem `--gravar` — sem acessar o Zotero nem exigir baixa

### Requirement: Exportação ausente é defasagem, nunca DADOS
Nos comandos que conferem as cópias de execução com o Zotero (os que aceitam `--rebaixar`), a
exportação ausente no cache local SHALL ser obtida do Zotero, com o marcador, antes da leitura
e antes do relato das defasagens; obtida, MUST NOT figurar como defasagem. Só a exportação que
a leitura não obteve — o Zotero não respondeu, ou o comando não confere as cópias — é
defasagem: MUST NOT sair DADOS nem FONTE_EXTERNA por isso, e o comando SHALL prosseguir com o
que houver, nomeando o comando que a obtém com a base, a expressão e a execução. Depois da
primeira falta de resposta do Zotero, o comando MUST NOT fazer novo pedido ao Zotero para
obter outra exportação ausente: as restantes são defasagem pelo mesmo motivo.

#### Scenario: Exportação ausente na derivação
- **WHEN** a execução da EB4 da WoS não tem exportação no cache local e o Zotero responde
- **THEN** `corpus derivar` baixa a exportação, com o marcador, deriva sobre ela, não registra
  defasagem da obtenção e sai com OK

#### Scenario: Exportação ausente na recuperação
- **WHEN** as execuções da EB4 e da EB5 não têm exportação no cache local e o Zotero responde
- **THEN** `indicadores medir --recuperacao` baixa as exportações antes de ler, mede sobre
  elas e não relata exportação ausente

#### Scenario: Exportação ausente sem resposta do Zotero
- **WHEN** duas execuções lidas não têm exportação no cache e o Zotero não responde ao pedido
  da primeira
- **THEN** o comando não faz pedido para a segunda, prossegue com o que há, registra as duas
  exportações como defasagem, cada uma com `buscas obter` com a sua base, expressão e
  execução, e não sai com DADOS nem FONTE_EXTERNA por isso

#### Scenario: Exportação ausente em comando que não confere
- **WHEN** a execução da EB4 da WoS não tem exportação no cache e se executa `corpus contar`
- **THEN** o comando não acessa o Zotero, prossegue com o que há e registra a defasagem da
  obtenção, nomeando `buscas obter` com a base, a expressão e a execução
