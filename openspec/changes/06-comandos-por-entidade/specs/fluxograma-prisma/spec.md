## MODIFIED Requirements

### Requirement: Mapeamento das etapas no Zotero
O arquivo de `[execucao] mapeamento_zotero` SHALL ter uma tabela por etapa mapeada, entre
`triagem_titulo_resumo`, `texto_completo` e `incluidos`, cada uma com exatamente um de
`colecao` (chave de coleção do Zotero) ou `etiqueta` (nome de etiqueta). O conjunto de uma
etapa SHALL ser o dos itens que chegaram a ela. Etapa fora das três, chave alheia, os dois
campos juntos ou nenhum deles MUST reprovar `corpus validar`, nomeando a etapa e a chave.

#### Scenario: Etapa mapeada por coleção
- **WHEN** o arquivo traz `[triagem_titulo_resumo]` com `colecao = "AB12CD34"`
- **THEN** `corpus validar` não reprova o mapeamento

#### Scenario: Coleção e etiqueta juntas
- **WHEN** `[incluidos]` traz `colecao` e `etiqueta`
- **THEN** `corpus validar` reprova, nomeando `incluidos` e os dois campos

#### Scenario: Etapa desconhecida
- **WHEN** o arquivo traz `[elegibilidade]`
- **THEN** `corpus validar` reprova, nomeando `elegibilidade` e as etapas aceitas

### Requirement: Mapeamento ausente
O arquivo de `[execucao] mapeamento_zotero` ausente SHALL ser aceito e equivale a nenhuma
etapa mapeada.

#### Scenario: Arquivo ausente
- **WHEN** o arquivo de `[execucao] mapeamento_zotero` não existe
- **THEN** `corpus validar` não reprova, e a pasta da execução continua fechada

### Requirement: Instantâneo das chaves por etapa
`corpus contar --gravar` SHALL gravar no arquivo de `[execucao] instantaneo_prisma`, para
cada etapa mapeada, a origem (coleção ou etiqueta) e a lista ordenada das chaves dos itens, e
a data e hora da gravação. O instantâneo MUST NOT conter contagem. Com divergência ou coleção
ausente, o comando MUST NOT gravar. Sem `--gravar`, nada se grava. O arquivo ausente SHALL ser
aceito por `corpus validar`.

#### Scenario: Gravação
- **WHEN** se executa `corpus contar --gravar` sem divergência, com a triagem mapeada
- **THEN** o instantâneo traz `triagem_titulo_resumo` com a coleção e as chaves ordenadas, e
  nenhum campo de contagem

#### Scenario: Divergência impede a gravação
- **WHEN** há incluído fora do texto completo e se executa `corpus contar --gravar`
- **THEN** o comando sai com REPROVADO, e o arquivo do instantâneo não muda
