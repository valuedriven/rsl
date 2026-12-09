## MODIFIED Requirements

### Requirement: Análises leem a cópia conferida com o Zotero
Todo subcomando que usa a cópia da coleção de sementes SHALL, quando ela não existir, obtê-la
do Zotero pela via de `[zotero] acesso` e gravá-la com o marcador antes de calcular. Todo
subcomando que lê exportações de execução SHALL, antes de calcular, conferir com o
Zotero cada cópia local de que precisa (de cada execução e da coleção de sementes), pelo
marcador gravado com a cópia. A cópia SHALL ser baixada de novo quando:
- não existir;
- não tiver marcador;
- tiver sido lida por outra via;
- o Zotero indicar mudança desde a versão do marcador.

Com `--force`, todas as cópias SHALL ser baixadas de novo, sem conferência. A execução de
retorno zero, que não tem coleção no Zotero nem exportação, MUST NOT ser conferida: vale como
zero registros. `projeto mostrar` e `projeto avaliar` MUST NOT conferir a cópia existente nem
acessar o Zotero para conferi-la: leem a cópia existente; ausente a cópia, SHALL obtê-la como
os demais. Falha de acesso ao Zotero MUST fazer o subcomando
sair com FONTE_EXTERNA antes de qualquer cálculo, sem nova tentativa e sem usar a cópia não
conferida. A saída SHALL dizer, por cópia, se foi reaproveitada ou baixada, e por quê.

#### Scenario: Cache ausente
- **WHEN** uma execução registrada tem coleção no Zotero e nenhuma cópia dela está no disco
- **THEN** `expressoes derivar` baixa a cópia do Zotero, grava o marcador e calcula

#### Scenario: Execução registrada só com arquivo
- **WHEN** uma execução registrada tem `registros_lidos` zero e não tem coleção no Zotero
- **THEN** `expressoes derivar`, `sensibilidade medir` e `dados validar` a leem como zero
  registros, sem conferir cópia nem acessar o Zotero

#### Scenario: Dossiê sem rede
- **WHEN** se executa `projeto mostrar` ou `projeto avaliar` com a cópia das execuções e a das
  sementes presentes e sem acesso ao Zotero
- **THEN** o cálculo usa a cópia existente, sem conferir, e nada é baixado

#### Scenario: Dossiê com cópia das sementes ausente
- **WHEN** se executa `projeto mostrar` sem a cópia das sementes e com o Zotero disponível
- **THEN** a cópia é obtida pela via configurada e gravada com o marcador antes do cálculo,
  sem conferir versão de cópia anterior porque não havia cópia

#### Scenario: Cópia das sementes ausente
- **WHEN** o arquivo de `[temporarios] zotero` não existe e se executa `dados validar`, com o
  Zotero disponível
- **THEN** a cópia é obtida pela via configurada, gravada com o marcador, e a validação segue

#### Scenario: Cópia das sementes ausente e Zotero fechado
- **WHEN** o arquivo de `[temporarios] zotero` não existe, o Zotero não responde e se executa
  `dados validar`
- **THEN** o subcomando sai com FONTE_EXTERNA, nomeia a via e a coleção, e nenhum dado é
  validado

#### Scenario: Nada mudou no Zotero
- **WHEN** todas as cópias têm marcador e o Zotero não mudou desde a versão marcada
- **THEN** `indicadores gerar` reaproveita as cópias, nenhum item é baixado, e a saída diz
  "atualizada" para cada uma

#### Scenario: Item alterado na coleção
- **WHEN** um item de uma coleção de execução foi alterado no Zotero depois da cópia
- **THEN** só a cópia dessa execução é baixada de novo, e a saída nomeia a execução e o
  motivo

#### Scenario: Força
- **WHEN** se executa `indicadores gerar --force`
- **THEN** todas as cópias são baixadas de novo, mesmo sem mudança no Zotero

#### Scenario: Zotero fechado
- **WHEN** `[zotero] acesso = "local"`, o Zotero não está aberto e se executa
  `indicadores gerar` com as cópias presentes
- **THEN** a saída termina com FONTE_EXTERNA, nomeia a via, e nenhum indicador é calculado
