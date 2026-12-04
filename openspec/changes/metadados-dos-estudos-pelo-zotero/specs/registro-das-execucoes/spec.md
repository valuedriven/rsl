## MODIFIED Requirements

### Requirement: Exportação preservada no cache
`busca importar` SHALL importar a exportação para a coleção da execução. Em seguida, SHALL
gravar em `<[dados] execucoes>/<sigla>/<identificador>.ris`, de forma atômica e com o
marcador de atualização, a cópia baixada dessa coleção no Zotero. O arquivo exportado pela
base MUST NOT ser a fonte do cache. Depois do registro, apagá-lo não muda nenhum resultado.
O cache MUST ter `registros_lidos` registros. Se não tiver, a importação SHALL sair com DADOS
e nomear a execução.

#### Scenario: Cache gravado no registro
- **WHEN** uma execução é registrada com sucesso
- **THEN** o cache existe no caminho do identificador, com marcador, tem `registros_lidos`
  registros e traz os campos como estão nos itens da coleção no Zotero

#### Scenario: Cache ausente
- **WHEN** uma análise precisa de uma execução cujo cache não existe
- **THEN** a análise baixa a cópia do Zotero e roda normalmente

#### Scenario: Exportação da base apagada
- **WHEN** o arquivo exportado pela base é apagado depois do registro
- **THEN** `busca indicadores` e `conferencia sensibilidade` dão o mesmo resultado de antes

### Requirement: Reobtenção da exportação
O download da cópia de uma execução SHALL ler a coleção da execução em RIS, pela via
configurada, e recompô-la com os itens que a deduplicação moveu, buscados pela chave
registrada em `duplicatas`. A cópia MUST ter `registros_lidos` registros. Item movido ausente
da biblioteca, ou contagem diferente, MUST sair com DADOS, sem sobrescrever o cache anterior
e sem calcular. `busca obter` faz esse download sob pedido, sempre, como `--force` de uma
execução.

#### Scenario: Reobtenção antes da deduplicação
- **WHEN** a coleção ainda tem todos os registros e `duplicatas_removidas` é zero
- **THEN** a cópia baixada tem `registros_lidos` registros

#### Scenario: Reobtenção depois da deduplicação
- **WHEN** a deduplicação moveu itens para a coleção de duplicatas
- **THEN** a cópia baixada reúne os itens da execução e os movidos e tem `registros_lidos`
  registros

#### Scenario: Item movido ausente
- **WHEN** um item registrado em `duplicatas` não existe mais na biblioteca
- **THEN** o download sai com DADOS, nomeia o item e não sobrescreve o cache
