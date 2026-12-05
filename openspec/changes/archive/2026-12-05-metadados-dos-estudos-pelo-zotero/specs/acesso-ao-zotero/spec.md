## RENAMED Requirements

- FROM: `### Requirement: Análises leem a exportação só do disco`
- TO: `### Requirement: Análises leem a cópia conferida com o Zotero`

## MODIFIED Requirements

### Requirement: Análises leem a cópia conferida com o Zotero
Todo subcomando que lê exportações de execução SHALL, antes de calcular, conferir com o
Zotero cada cópia local de que precisa (de cada execução e da coleção de sementes), pelo
marcador gravado com a cópia. A cópia SHALL ser baixada de novo quando:
- não existir;
- não tiver marcador;
- tiver sido lida por outra via;
- o Zotero indicar mudança desde a versão do marcador.

Com `--force`, todas as cópias SHALL ser baixadas de novo, sem conferência. A execução de
retorno zero, que não tem coleção no Zotero nem exportação, MUST NOT ser conferida: vale como
zero registros. `projeto panorama` e `projeto avaliar` MUST NOT conferir cópia nem acessar o
Zotero: leem a cópia existente, como antes. Falha de acesso ao Zotero MUST fazer o subcomando
sair com FONTE_EXTERNA antes de qualquer cálculo, sem nova tentativa e sem usar a cópia não
conferida. A saída SHALL dizer, por cópia, se foi reaproveitada ou baixada, e por quê.

#### Scenario: Cache ausente
- **WHEN** uma execução registrada tem coleção no Zotero e nenhuma cópia dela está no disco
- **THEN** `busca derivar` baixa a cópia do Zotero, grava o marcador e calcula

#### Scenario: Execução registrada só com arquivo
- **WHEN** uma execução registrada tem `registros_lidos` zero e não tem coleção no Zotero
- **THEN** `busca derivar`, `conferencia sensibilidade` e `dados conferir` a leem como zero
  registros, sem conferir cópia nem acessar o Zotero

#### Scenario: Dossiê sem rede
- **WHEN** se executa `projeto panorama` ou `projeto avaliar` com a cópia das execuções presente
  e sem acesso ao Zotero
- **THEN** o cálculo usa a cópia existente, sem conferir, e nada é baixado

#### Scenario: Nada mudou no Zotero
- **WHEN** todas as cópias têm marcador e o Zotero não mudou desde a versão marcada
- **THEN** `busca indicadores` reaproveita as cópias, nenhum item é baixado, e a saída diz
  "atualizada" para cada uma

#### Scenario: Item alterado na coleção
- **WHEN** um item de uma coleção de execução foi alterado no Zotero depois da cópia
- **THEN** só a cópia dessa execução é baixada de novo, e a saída nomeia a execução e o
  motivo

#### Scenario: Força
- **WHEN** se executa `busca indicadores --force`
- **THEN** todas as cópias são baixadas de novo, mesmo sem mudança no Zotero

#### Scenario: Zotero fechado
- **WHEN** `[zotero] acesso = "local"`, o Zotero não está aberto e se executa
  `busca indicadores`
- **THEN** a saída termina com FONTE_EXTERNA, nomeia a via, e nenhum indicador é calculado

## ADDED Requirements

### Requirement: Marcador de atualização da cópia
Cada cópia baixada do Zotero SHALL ter um marcador gravado junto, com estes dados:
- biblioteca, coleção e via;
- versão da biblioteca na leitura;
- versão de cada item lido, inclusive os itens movidos pela deduplicação;
- data e hora da leitura.

O marcador SHALL ser gravado depois da cópia, e só se ela foi gravada inteira. A conferência
SHALL tratar como desatualizada a cópia em que um destes casos ocorre:
- a versão de algum item difere da marcada;
- entrou ou saiu item da coleção;
- algum item marcado foi apagado da biblioteca.

Mudança só em itens fora da coleção MUST NOT forçar novo download.

#### Scenario: Mudança em outra coleção
- **WHEN** a biblioteca mudou de versão só por alteração num item de outra coleção
- **THEN** a cópia é reaproveitada e marcada como atualizada

#### Scenario: Item retirado da coleção
- **WHEN** um item da execução foi retirado da coleção no Zotero
- **THEN** a cópia é baixada de novo, e a conferência de `registros_lidos` reprova com DADOS

#### Scenario: Download interrompido
- **WHEN** o download da cópia é interrompido
- **THEN** a cópia e o marcador anteriores ficam intactos e o subcomando sai sem calcular
