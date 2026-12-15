# fluxograma-prisma Specification

## Purpose
Dar ao fluxograma PRISMA uma origem calculável: cada etapa posterior à identificação ligada,
em arquivo versionado, à coleção ou etiqueta do Zotero que a materializa, e as contagens
calculadas do registro das execuções e desse mapeamento, com o instantâneo das chaves que
permite repeti-las sem o Zotero.

## Requirements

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

### Requirement: Contagens do fluxograma
`corpus contar` SHALL exibir os registros identificados por base (soma de `registros_lidos`
das execuções ativas da expressão que o protocolo declara executada), o total, as duplicatas
removidas (soma de `duplicatas_removidas` das mesmas execuções), os triados, os excluídos na
triagem, os avaliados em texto completo, os excluídos no texto completo e os incluídos. As
execuções das expressões de fidelidade e da expressão de controle MUST NOT entrar nos
identificados. Cada etapa conta os itens distintos do seu conjunto; cada exclusão, a diferença
para o conjunto da etapa seguinte.

#### Scenario: Saída em JSON
- **WHEN** se executa `corpus contar --json`
- **THEN** a saída traz as mesmas contagens e a origem de cada uma

#### Scenario: Triagem mapeada
- **WHEN** a triagem por título e resumo está mapeada a uma coleção com 120 itens e o texto
  completo a uma etiqueta com 30 itens, todos também na coleção da triagem
- **THEN** a saída traz 120 triados, 90 excluídos na triagem, 30 avaliados em texto completo,
  e os excluídos no texto completo e os incluídos como não mapeados

#### Scenario: Expressões fora do corpus
- **WHEN** a WoS tem execuções ativas da executada com 183 registros lidos, de duas
  expressões de fidelidade com 49 e 53 e da expressão de controle com 4 798
- **THEN** os identificados da WoS são 183

#### Scenario: Lotes de uma consulta
- **WHEN** a expressão executada da ERIC foi exportada em oito lotes ativos, cada um com o
  retorno 1 515 da consulta e registros lidos que somam 1 515
- **THEN** os identificados da ERIC são 1 515, e não oito vezes o retorno

### Requirement: Etapa não mapeada não é zero
Etapa não mapeada SHALL aparecer como não mapeada, MUST NOT aparecer como zero, e as
contagens que dependem dela também; sem etapa mapeada, o comando MUST NOT acessar o Zotero.

#### Scenario: Só a identificação
- **WHEN** nenhuma etapa está mapeada e WoS e Scopus têm execuções ativas
- **THEN** a saída traz os identificados por base, o total e as duplicatas removidas, e as
  etapas seguintes como não mapeadas, sem acessar o Zotero

#### Scenario: Etapa vazia não é etapa ausente
- **WHEN** `incluidos` está mapeado a uma etiqueta que nenhum item tem
- **THEN** a saída traz zero incluídos, e não "não mapeada"

### Requirement: Divergências entre etapas
`corpus contar` SHALL conferir que o conjunto de cada etapa está contido no da etapa
anterior mapeada e que os triados igualam o total identificado menos as duplicatas removidas.
Cada divergência SHALL ser listada com as contagens envolvidas e, para itens fora da etapa
anterior, as chaves dos itens; havendo divergência, o comando SHALL sair com REPROVADO, sem
corrigir nenhum conjunto.

#### Scenario: Incluído fora do texto completo
- **WHEN** um item tem a etiqueta de `incluidos` e não está no conjunto de `texto_completo`
- **THEN** a saída lista a chave do item e sai com REPROVADO

#### Scenario: Triados diferentes da identificação depurada
- **WHEN** a identificação dá 500 registros, as duplicatas removidas 80 e a triagem 410
- **THEN** a saída nomeia as três contagens e sai com REPROVADO

### Requirement: Coleção do mapeamento conferida
Antes de contar, `corpus contar` SHALL conferir que cada coleção mapeada existe na biblioteca
configurada. Coleção ausente MUST sair com REPROVADO, nomeando a etapa e a chave, sem exibir
contagem de etapa. A leitura do Zotero SHALL seguir a via e as regras de acesso da
configuração.

#### Scenario: Coleção apagada
- **WHEN** `texto_completo` aponta uma coleção que não existe mais
- **THEN** o comando sai com REPROVADO, nomeando `texto_completo` e a chave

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

### Requirement: Contagem pelo instantâneo
`corpus contar --copia` SHALL calcular as contagens do registro das execuções e do
instantâneo gravado, MUST NOT acessar o Zotero e SHALL dar as mesmas contagens que a leitura
do Zotero deu na gravação. Etapa mapeada e ausente do instantâneo, ou origem do instantâneo
diferente da do mapeamento, MUST sair com REPROVADO, nomeando a etapa. Sem o arquivo do
instantâneo, o comando sai com USO.

#### Scenario: Repetição sem o Zotero
- **WHEN** se executa `corpus contar --gravar` e depois `corpus contar --copia` sem
  mudar o registro
- **THEN** as contagens das duas execuções são iguais, e a segunda não acessa o Zotero

#### Scenario: Mapeamento mudado depois do instantâneo
- **WHEN** `incluidos` passa de uma etiqueta a uma coleção depois da gravação
- **THEN** `corpus contar --copia` sai com REPROVADO, nomeando `incluidos`

### Requirement: Autoteste prova as contagens
O autoteste SHALL provar, com Zotero sintético, a contagem só da identificação, a etapa por
coleção, a etapa por etiqueta, a etapa vazia, a divergência de inclusão, a divergência da
triagem, a coleção ausente, a gravação e a recusa dela, e a contagem pelo instantâneo; cada
caso de conferência MUST falhar com a conferência correspondente desligada.

#### Scenario: Leitura viva sem pedido
- **WHEN** o autoteste conta só a identificação ou lê o instantâneo, com a leitura viva
  habilitada e um cliente que registra pedidos
- **THEN** o cliente não recebe pedido algum

#### Scenario: Conferência de inclusão desligada
- **WHEN** a conferência de etapa contida na anterior é desligada
- **THEN** o caso do incluído fora do texto completo falha
