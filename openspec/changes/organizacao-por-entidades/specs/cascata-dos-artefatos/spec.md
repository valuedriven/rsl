## MODIFIED Requirements

### Requirement: Grafo declarado em fonte única
O grafo SHALL ser lido do arquivo de `[gestao] avaliacao`, com componentes e arestas que
declaram `de`, `para`, `tipo` (`construcao`, `conferencia` ou `manual`), a verificação e a
ação. O grafo MUST ser acíclico.

#### Scenario: Grafo válido
- **WHEN** o arquivo declara `FCT3` para `QT3` e `QT3` para `STR3`
- **THEN** `dependencias mostrar` percorre a cadeia e lista os dependentes

#### Scenario: Ciclo
- **WHEN** o grafo declara `A` para `B` e `B` para `A`
- **THEN** a leitura termina com REPROVADO, nomeando o ciclo

#### Scenario: Tipo inválido
- **WHEN** uma aresta declara `tipo = "depende"`
- **THEN** a leitura termina com PROTOCOLO_ILEGIVEL, nomeando o valor

### Requirement: Componente declarado no vocabulário do projeto
Cada componente SHALL declarar `fonte` (`protocolo`, `codigo` ou `artefato`); o de código
nomeia o módulo, e o de artefato, a chave de caminho do `config.toml` em `chave`, nunca o
caminho. Componente de artefato com `caminho`, ou com `chave` que não é chave de caminho da
configuração, MUST reprovar a leitura com PROTOCOLO_ILEGIVEL, nomeando o componente. Todo
componente citado MUST existir no vocabulário declarado — no protocolo, no código ou nos
artefatos do projeto.

#### Scenario: Componente de código
- **WHEN** o arquivo declara o engine de derivação e o adaptador por base como componentes de código
- **THEN** `dependencias mostrar ENG` lista os procedimentos que dependem dele, com a ação de cada aresta

#### Scenario: Componente inexistente
- **WHEN** uma aresta cita `FCT9`, que não existe no protocolo nem no vocabulário declarado
- **THEN** a leitura termina com REPROVADO, nomeando `FCT9` e a aresta

#### Scenario: Artefato por caminho
- **WHEN** o componente `EXEC` declara `caminho` em vez de `chave`
- **THEN** a leitura termina com PROTOCOLO_ILEGIVEL, nomeando `EXEC` e dizendo que se declara
  a chave

#### Scenario: Artefato por chave
- **WHEN** o componente `EXEC` declara `chave = "execucao.registro"`
- **THEN** o panorama e o estado das arestas resolvem o caminho pela configuração

### Requirement: Mapa do panorama derivado do grafo
`projeto mostrar --mapa` SHALL derivar o encadeamento do mesmo grafo, com o estado de cada
componente. Sem o arquivo de avaliação, o mapa mínimo MUST listar só os artefatos conhecidos
e MUST NOT inventar arestas.

#### Scenario: Mapa com grafo
- **WHEN** o grafo existe e declara `FCT -> QT -> STR -> ENG -> PROC`
- **THEN** `projeto mostrar --mapa` mostra essa cadeia, com `ok`, `defasado`, `ausente` ou
  `não medido` por componente

#### Scenario: Mapa sem grafo
- **WHEN** o arquivo de `[gestao] avaliacao` não existe
- **THEN** o mapa mínimo mostra os artefatos e diz que o grafo não está configurado, sem
  arestas inventadas
