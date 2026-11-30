# cascata-dos-artefatos Specification

## Purpose

Tornar explícito o que cada componente do projeto arrasta, com um grafo declarado que alimenta
a análise de impacto prospectiva e o estado retrospectivo das arestas.

## Requirements

### Requirement: Grafo declarado em fonte única
O grafo SHALL ser lido do arquivo de `[documentos] avaliacao` (no projeto,
`docs/avaliacao.toml`), com componentes e arestas que declaram `de`, `para`, `tipo`
(`construcao`, `conferencia` ou `manual`), a verificação e a ação. O grafo MUST ser acíclico.

#### Scenario: Grafo válido
- **WHEN** o arquivo declara `FCT3` para `CT3` e `CT3` para `STR3`
- **THEN** `projeto impacto` percorre a cadeia e lista os dependentes

#### Scenario: Ciclo
- **WHEN** o grafo declara `A` para `B` e `B` para `A`
- **THEN** a leitura termina com REPROVADO, nomeando o ciclo

#### Scenario: Tipo inválido
- **WHEN** uma aresta declara `tipo = "depende"`
- **THEN** a leitura termina com PROTOCOLO_ILEGIVEL, nomeando o valor

### Requirement: Componente declarado no vocabulário do projeto
Cada componente SHALL declarar `fonte` (`protocolo`, `codigo` ou `artefato`); o de código
nomeia o módulo, e o de artefato, o caminho. Todo componente citado MUST existir no vocabulário
declarado — no protocolo, no código ou nos artefatos do projeto.

#### Scenario: Componente de código
- **WHEN** o arquivo declara o engine de derivação e o adaptador por base como componentes de código
- **THEN** `projeto impacto ENG` lista os procedimentos que dependem dele, com a ação de cada aresta

#### Scenario: Componente inexistente
- **WHEN** uma aresta cita `FCT9`, que não existe no protocolo nem no vocabulário declarado
- **THEN** a leitura termina com REPROVADO, nomeando `FCT9` e a aresta

### Requirement: Aresta de construção imposta
Aresta `construcao` SHALL nomear a verificação que reprova a saída defasada da fonte. Se a
verificação não existir, ou não reprovar o defeito injetado, o grafo MUST reprovar; a aresta
não pode prometer garantia que o projeto não tem. A aresta que passa pelo engine e pelo
adaptador é provada pelo autoteste do engine/adaptador e por `documentos conferir`, que
reprova o procedimento defasado.

#### Scenario: Aresta imposta
- **WHEN** a aresta `CT3` para `STR3` nomeia `documentos conferir`
- **THEN** o autoteste confirma que `STR3` defasada reprova

#### Scenario: Aresta do engine
- **WHEN** a aresta `ENG` para `PROC` nomeia `documentos conferir`
- **THEN** o autoteste confirma que o procedimento gerado de uma STR defasada reprova, e
  `projeto autoteste` prova o engine

#### Scenario: Aresta sem verificação
- **WHEN** a aresta de construção nomeia verificação que não reprova o defeito
- **THEN** o grafo termina com REPROVADO, nomeando a aresta

#### Scenario: Aresta de conferência
- **WHEN** a aresta é `conferencia`
- **THEN** ela nomeia a métrica e a origem do limiar

### Requirement: Impacto prospectivo
`projeto impacto COMPONENTE` SHALL imprimir o fecho transitivo dos dependentes, em ordem
topológica, com o tipo de cada aresta e a ação exigida: regenerar, remedir ou revisar.
Componente fora do grafo MUST terminar com USO, listando os componentes conhecidos.

#### Scenario: Impacto de um termo
- **WHEN** se executa `projeto impacto CT3`
- **THEN** a saída lista `STR3`, as expressões que a usam e os procedimentos, com a ação de
  cada aresta

#### Scenario: Ordem topológica
- **WHEN** um componente tem dois níveis de dependentes
- **THEN** a fonte aparece antes do dependente na saída

#### Scenario: Componente desconhecido
- **WHEN** se executa `projeto impacto FCT9`
- **THEN** a saída tem o código USO e lista os componentes conhecidos

### Requirement: Estado retrospectivo
`projeto cascata` SHALL percorrer as arestas e relatar o estado corrente: `construcao` pelo
resultado da verificação, `conferencia` pela última medição contra o limiar, `manual` como
não detectável automaticamente e componente de código como provado pelo autoteste, não
executado por padrão. Aresta `manual` MUST NOT ser apresentada como verificada.

#### Scenario: Defasagem
- **WHEN** a `STR3` difere da string gerada do quadro
- **THEN** a aresta correspondente é relatada como defasada

#### Scenario: Métrica sem dado
- **WHEN** a aderência não foi medida
- **THEN** a aresta de conferência sai como `sem dado`, e não como `ok`

#### Scenario: Aresta manual
- **WHEN** a aresta da questão para os objetivos é `manual`
- **THEN** ela é listada como `não detectável`, com a skill que a revisa

#### Scenario: Componente de código
- **WHEN** a aresta é de código e o autoteste não foi executado nesta chamada
- **THEN** o estado sai como `prova no autoteste, não executada`, e não como `ok`

#### Scenario: Grafo sem defeito
- **WHEN** todas as arestas de construção estão atualizadas
- **THEN** o comando termina com OK

### Requirement: Mapa do panorama derivado do grafo
`projeto panorama --mapa` SHALL derivar o encadeamento do mesmo grafo, com o estado de cada
componente. Sem o arquivo de avaliação, o mapa mínimo MUST listar só os artefatos conhecidos
e MUST NOT inventar arestas.

#### Scenario: Mapa com grafo
- **WHEN** o grafo existe e declara `FCT -> CT -> STR -> ENG -> PROC`
- **THEN** `projeto panorama --mapa` mostra essa cadeia, com `ok`, `defasado`, `ausente` ou
  `não medido` por componente

#### Scenario: Mapa sem grafo
- **WHEN** `docs/avaliacao.toml` não existe
- **THEN** o mapa mínimo mostra os artefatos e diz que o grafo não está configurado, sem
  arestas inventadas

### Requirement: Impacto declarado no registro de decisão
Toda emenda que altere componente do grafo SHALL declarar, antes de ser registrada no
histórico, os dependentes impactados lidos de `projeto impacto`, com as ações exigidas. O
registro MUST citar os componentes e as ações, sem transcrever contagem.

#### Scenario: Emenda com impacto
- **WHEN** uma emenda altera `CT3`
- **THEN** a entrada do histórico nomeia `STR3` e os procedimentos, e as ações de cada aresta

#### Scenario: Emenda de aresta manual
- **WHEN** a aresta impactada é `manual`
- **THEN** a entrada declara a revisão manual, e não uma verificação automática
