## RENAMED Requirements

- FROM: `### Requirement: Comandos de análise não consultam o Zotero`
- TO: `### Requirement: Cópia das sementes renovada pelas análises`

## MODIFIED Requirements

### Requirement: Cópia das sementes renovada pelas análises
O subcomando que lê exportações de execução e usa sementes SHALL conferir a cópia em
`[dados] zotero` com a coleção de sementes, pelo marcador de atualização, e baixá-la de novo
quando estiver desatualizada ou com `--force`. A cópia é a mesma que a etapa de cópia de
`sementes sincronizar --gravar` produz. Os demais subcomandos que usam sementes SHALL ler os
dados do Zotero só dessa cópia, sem acesso à rede. Todos SHALL imprimir a data e hora da
cópia lida.

#### Scenario: Sem rede
- **WHEN** se executa `documentos conferir` sem acesso à rede e com a cópia presente
- **THEN** o comando termina normalmente e informa a data da cópia usada

#### Scenario: Cópia ausente
- **WHEN** o arquivo de `[dados] zotero` não existe e se executa um subcomando que não lê
  exportações de execução
- **THEN** o subcomando sai com o código DADOS e a mensagem indica `sementes sincronizar --gravar`

#### Scenario: Recuperação com cópia renovada
- **WHEN** o título de uma semente mudou no Zotero depois da última cópia e se executa
  `recuperacao medir`
- **THEN** a cópia é baixada de novo antes da medição, que usa o título atual

### Requirement: Plano de complemento do Zotero
A etapa de complemento de `sementes sincronizar --gravar` SHALL imprimir, por item, o que grava
no Zotero a partir das respostas da OpenAlex, do Crossref e da cópia da coleção. O plano se
limita aos campos de `[metadados] campos` e a itens em que o campo está vazio:
- o resumo da OpenAlex ou, na falta dele, o do Crossref;
- as palavras-chave da OpenAlex, só no item sem nenhuma etiqueta;
- o idioma da OpenAlex.

Campo fora de `[metadados] campos` MUST NOT entrar no plano. Sem `--gravar`,
`sementes sincronizar` MUST NOT rodar a etapa de complemento nem gravar nada.

#### Scenario: Resumo já preenchido
- **WHEN** o item já tem resumo e a OpenAlex traz outro
- **THEN** o plano não inclui o resumo desse item

#### Scenario: Sem --gravar
- **WHEN** se executa `sementes sincronizar` sem `--gravar`
- **THEN** o plano do alinhamento é impresso, a etapa de complemento não roda e nenhum item do
  Zotero muda

#### Scenario: Campo fora da configuração
- **WHEN** `[metadados] campos = ["resumo"]` e a OpenAlex traz palavras-chave para uma semente
  sem etiqueta
- **THEN** o plano de complemento não acrescenta etiquetas a esse item

### Requirement: Gravação no Zotero só acrescenta
A etapa de complemento de `sementes sincronizar --gravar` SHALL aplicar o plano item a item,
com controle de versão do item, sem apagar etiqueta nem sobrescrever resumo ou idioma. A cada
item gravado, SHALL acrescentar ao `Extra` a linha de proveniência do complemento. Conflito
de versão, limite de uso ou pedido de espera do Zotero SHALL interromper a gravação sem nova
tentativa. Ao terminar, a etapa SHALL regravar a cópia da coleção.

#### Scenario: Conflito de versão
- **WHEN** o item foi alterado no Zotero depois da cópia e a gravação recebe conflito de versão
- **THEN** a gravação para nesse item, os itens anteriores ficam gravados e a saída nomeia o DOI e pede um novo `sementes sincronizar --gravar`

#### Scenario: Etiquetas existentes preservadas
- **WHEN** um item com 15 etiquetas tem resposta da OpenAlex com 5 palavras-chave
- **THEN** o item continua com as mesmas 15 etiquetas, porque a OpenAlex só preenche
  palavras-chave em branco
