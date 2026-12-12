## MODIFIED Requirements

### Requirement: Análises leem a cópia conferida com o Zotero
Todo subcomando que usa as sementes SHALL, por padrão, ler a coleção de sementes viva do
Zotero, pela via de `[zotero] acesso`, e MUST NOT gravar `[temporarios] zotero` nem conferir
cópia das sementes. Com `--copia`, o subcomando SHALL ler o instantâneo de
`[temporarios] zotero`, sem acessar o Zotero; o instantâneo ausente ou ilegível MUST sair com
DADOS, nomeando `sementes sincronizar --gravar`, e o instantâneo de outra biblioteca ou
coleção MUST sair com DADOS, nomeando as duas. A leitura viva que falhar MUST sair com
FONTE_EXTERNA antes de qualquer cálculo, nomeando a via e a coleção, sem nova tentativa e sem
cair no instantâneo. Todo subcomando que lê exportações de execução SHALL, antes de calcular,
conferir com o Zotero cada cópia de execução de que precisa, pelo marcador gravado com a
cópia. A cópia de execução SHALL ser baixada de novo quando não existir, não tiver marcador,
tiver sido lida por outra via ou o Zotero indicar mudança desde a versão do marcador. Com
`--rebaixar`, as cópias de execução SHALL ser baixadas de novo, sem conferência;
`--rebaixar` MUST NOT baixar nem regravar o instantâneo das sementes. A execução de retorno zero, que não tem
coleção no Zotero nem exportação, MUST NOT ser conferida: vale como zero registros.
`projeto mostrar` e `projeto avaliar` MUST NOT conferir as cópias de execução nem acessar o
Zotero para conferi-las: leem as cópias existentes, e as sementes seguem a regra acima. A
saída SHALL dizer a origem das sementes — Zotero vivo, com via, coleção, versão e data e hora
da leitura, ou instantâneo, com via e data e hora — e, por cópia de execução, se foi
reaproveitada ou baixada e por quê. Com `[temporarios] usar_cache` verdadeira, as cópias de execução SHALL ser lidas, conferidas e renovadas pelas exigências "Cópia local conferida e renovada" e "Cópia local sem Zotero" de `cache-local`, sem FONTE_EXTERNA por falha do Zotero.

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
- **THEN** o cálculo usa a cópia existente, sem conferir, e nada é baixado; as sementes exigem
  `--copia` ou o Zotero vivo, conforme a regra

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
