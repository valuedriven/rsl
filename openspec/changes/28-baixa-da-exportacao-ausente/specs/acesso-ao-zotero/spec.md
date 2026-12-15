## MODIFIED Requirements

### Requirement: Análises leem a cópia conferida com o Zotero
Todo subcomando que usa as sementes SHALL, por padrão, ler a coleção de sementes viva do
Zotero, pela via de `[zotero] acesso`, e MUST NOT gravar `[temporarios] zotero` nem conferir
cópia das sementes. Com `--copia`, o subcomando SHALL ler o instantâneo de
`[temporarios] zotero`, sem acessar o Zotero; o instantâneo ausente ou ilegível MUST sair com
DADOS, nomeando `sementes sincronizar --gravar`, e o instantâneo de outra biblioteca ou
coleção MUST sair com DADOS, nomeando as duas. A leitura viva que falhar MUST sair com
FONTE_EXTERNA antes de qualquer cálculo, nomeando a via e a coleção, sem nova tentativa e sem
cair no instantâneo.

Toda leitura de exportação de execução, em qualquer subcomando, SHALL passar por um só ponto,
cujo primeiro passo é perguntar ao Zotero, pelo marcador da cópia, se a coleção da execução
tem versão mais atual. A cópia SHALL ser baixada, com o marcador, quando não existir, não tiver
marcador, tiver sido lida por outra via ou o Zotero indicar mudança desde a versão do
marcador; igual, SHALL ser usada sem download. Sem resposta do Zotero, com qualquer valor de
`[temporarios] usar_cache`, a cópia presente SHALL ser usada e relatada não verificada, com a
data da última verificação, e a ausente é defasagem ("Exportação ausente é defasagem, nunca
DADOS", de `vigencia-das-execucoes`); o subcomando MUST NOT sair com FONTE_EXTERNA por isso nem
fazer novo pedido ao Zotero por outra cópia. Com `--copia`, nenhuma cópia de execução é
conferida nem baixada: a presente é lida como está, relatada não verificada, e a ausente é
defasagem. Subcomando que não lê exportação de execução MUST NOT acessar o Zotero por ela. Com
`--rebaixar`, as cópias de execução que o comando lê SHALL ser baixadas de novo, sem
conferência; `--rebaixar` MUST NOT baixar nem regravar o instantâneo das sementes. A execução
de retorno zero, que não tem coleção no Zotero nem exportação, MUST NOT ser conferida: vale
como zero registros. A saída SHALL dizer a origem das sementes — Zotero vivo, com via, coleção,
versão e data e hora da leitura, ou instantâneo, com via e data e hora — e, por cópia de
execução, se foi reaproveitada, baixada ou usada não verificada, e por quê.

#### Scenario: Leitura viva padrão
- **WHEN** se executa `protocolo validar --sementes` sem `--copia` e o Zotero responde
- **THEN** as sementes são lidas da coleção viva, e nenhum arquivo de `[temporarios] zotero` é
  criado ou alterado

#### Scenario: Leitura viva não grava
- **WHEN** se executa `projeto mostrar` sem `--copia` e sem instantâneo no disco
- **THEN** o comando lê a coleção viva, calcula e termina sem criar `[temporarios] zotero`

#### Scenario: Instantâneo com --copia
- **WHEN** se executa `protocolo validar --sementes --copia` com o instantâneo presente e o Zotero
  desligado
- **THEN** o comando lê o instantâneo, sem acesso à rede, e informa a via e a data e hora da
  cópia

#### Scenario: Instantâneo ausente com --copia
- **WHEN** se executa `protocolo validar --sementes --copia` sem o arquivo de `[temporarios] zotero`
- **THEN** o subcomando sai com DADOS, nomeando `sementes sincronizar --gravar`, e nenhum
  cálculo é feito

#### Scenario: Instantâneo de outra coleção
- **WHEN** o instantâneo de `[temporarios] zotero` é de outra biblioteca ou coleção e se
  executa um subcomando com `--copia`
- **THEN** o subcomando sai com DADOS, nomeando a biblioteca e a coleção do instantâneo e as
  configuradas, e nenhum cálculo é feito

#### Scenario: Cache ausente
- **WHEN** uma execução registrada tem coleção no Zotero e nenhuma cópia dela está no disco
- **THEN** `expressoes contar` baixa a cópia do Zotero, grava o marcador e calcula

#### Scenario: Execução registrada só com arquivo
- **WHEN** uma execução registrada tem `registros_lidos` zero e não tem coleção no Zotero
- **THEN** `expressoes contar`, `indicadores medir --sensibilidade` e `buscas validar` a leem como zero
  registros, sem conferir cópia nem acessar o Zotero

#### Scenario: Dossiê sem rede
- **WHEN** se executa `projeto mostrar` ou `projeto avaliar` com a cópia das execuções presente
  e sem acesso ao Zotero
- **THEN** o cálculo usa a cópia existente, relatada não verificada, e nada é baixado; as
  sementes exigem `--copia` ou o Zotero vivo, conforme a regra

#### Scenario: Nada mudou no Zotero
- **WHEN** todas as cópias têm marcador e o Zotero não mudou desde a versão marcada
- **THEN** `indicadores gerar` reaproveita as cópias, nenhum item é baixado, e a saída diz
  "atualizada" para cada uma

#### Scenario: Item alterado na coleção
- **WHEN** um item de uma coleção de execução foi alterado no Zotero depois da cópia
- **THEN** só a cópia dessa execução é baixada de novo, e a saída nomeia a execução e o
  motivo

#### Scenario: Força
- **WHEN** se executa `indicadores gerar --rebaixar`
- **THEN** todas as cópias de execução são baixadas de novo, mesmo sem mudança no Zotero, e o
  instantâneo das sementes não é baixado nem regravado

#### Scenario: Zotero fechado
- **WHEN** `[zotero] acesso = "local"`, o Zotero não está aberto e se executa
  `indicadores gerar` sem `--copia`
- **THEN** a saída termina com FONTE_EXTERNA, nomeia a via, e nenhum indicador é calculado

#### Scenario: Primeiro passo é o Zotero
- **WHEN** a cópia de uma execução está presente, com marcador, fora do modo cache, e o Zotero
  tem versão mais atual da coleção
- **THEN** qualquer subcomando que lê essa exportação a baixa de novo antes de ler, e nenhum lê
  a cópia anterior

#### Scenario: Cópia presente sem resposta do Zotero
- **WHEN** o Zotero não responde à conferência da primeira cópia de execução, fora do modo
  cache, e o subcomando lê outras cópias presentes
- **THEN** o subcomando não faz outro pedido ao Zotero, usa as cópias presentes relatadas não
  verificadas e termina com o seu código normal, sem FONTE_EXTERNA por isso

#### Scenario: Cópias de execução com --copia
- **WHEN** se executa `indicadores medir --recuperacao --copia` com parte das cópias de
  execução presente e parte ausente
- **THEN** o comando não acessa a rede, lê as presentes relatadas não verificadas e registra as
  ausentes como defasagem

#### Scenario: Comando que não lê exportação
- **WHEN** se executa `corpus contar` com cópias de execução ausentes do cache
- **THEN** o comando não acessa o Zotero por elas e não as relata como exportação ausente
