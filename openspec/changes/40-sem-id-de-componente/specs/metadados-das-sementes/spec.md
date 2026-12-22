## MODIFIED Requirements


### Requirement: Ensaio seco por campo
`termos ensaiar` SHALL procurar os termos de cada faceta no título, nas palavras-chave e
no resumo de cada semente, por frase inteira e sem distinguir acento nem caixa, e imprimir
cada termo encontrado com o campo onde apareceu. Os termos de cada faceta SHALL ser os da
STR, com as formas de plural que ela traz. O comando MUST NOT gravar arquivo.

#### Scenario: Termo só no resumo
- **WHEN** o termo `ontology` da faceta dos artefatos de representação e organização do
  conhecimento aparece no resumo e não aparece no título
- **THEN** o ensaio imprime `ontology` nessa faceta da semente com a marca do resumo

#### Scenario: Nada gravado
- **WHEN** se executa `termos ensaiar`
- **THEN** nenhum arquivo do projeto é criado ou alterado

#### Scenario: Plural no título
- **WHEN** a string da faceta do domínio educacional traz `"trilha de aprendizagem"` e
  `"trilhas de aprendizagem"`, e o título de uma semente diz "trilhas de aprendizagem"
- **THEN** o ensaio imprime `trilhas de aprendizagem` nessa faceta da semente com a marca do
  título, e essa faceta não aparece como alinhada sem termo


### Requirement: Faceta alinhada sem termo
`termos ensaiar` SHALL listar, para cada semente, as facetas presentes em
`alinhamento_facetas` sem nenhum termo da faceta em campo algum, como indício de lacuna de
vocabulário.

#### Scenario: Indício de lacuna
- **WHEN** a semente tem a faceta das práticas do processo de ensino-aprendizagem no alinhamento
  e nenhum termo dessa faceta no título, nas palavras-chave ou no resumo
- **THEN** o ensaio lista essa faceta da semente como faceta alinhada sem termo


### Requirement: Cobertura lexical em dry run pelas facetas âncora
`termos ensaiar` SHALL imprimir, sob o rótulo "cobertura lexical (dry run)", para cada faceta âncora e para a conjunção de todas as
âncoras, o número e a proporção de sementes com ao menos um termo da STR de cada faceta
exigida no título, nas palavras-chave ou no resumo, sobre todas as sementes, e a mesma conta
restrita ao título.

#### Scenario: Âncoras do protocolo atual
- **WHEN** o protocolo declara as facetas dos artefatos de representação e organização do
  conhecimento e do domínio educacional como âncoras
- **THEN** o ensaio imprime uma linha para a primeira faceta e uma para a conjunção das duas,
  cada uma com numerador, denominador e proporção

#### Scenario: Denominador é o conjunto inteiro
- **WHEN** uma semente não tem termo da STR de uma faceta exigida
- **THEN** ela entra no denominador da composição e não no numerador

#### Scenario: Conta pelos três campos e só pelo título
- **WHEN** a semente tem o termo da faceta apenas no resumo
- **THEN** ela entra na conta pelos três campos e não entra na conta só pelo título

#### Scenario: Semente fora da composição
- **WHEN** uma semente não satisfaz uma composição âncora
- **THEN** o relato a lista nessa composição e indica se ela está alinhada à faceta em
  `alinhamento_facetas`

#### Scenario: Distinção da aderência
- **WHEN** o ensaio imprime a cobertura lexical
- **THEN** toda linha da medida traz a marca "dry run", e o relato diz que ela é calculada
  sobre a cópia do Zotero, que não é a recuperação das sementes de `indicadores medir --recuperacao`,
  calculada nas exportações das bases, e que não se compara ao limiar de recuperação das
  sementes

#### Scenario: Composição de uma âncora
- **WHEN** só uma faceta âncora é exigida
- **THEN** a semente satisfaz a composição com ao menos um termo da STR dessa faceta em
  qualquer dos três campos

#### Scenario: Composição de todas as âncoras
- **WHEN** todas as facetas âncora são exigidas
- **THEN** a semente só satisfaz a composição se tiver ao menos um termo da STR de cada uma
  delas em qualquer dos três campos


### Requirement: Item da biblioteca procurado pelo DOI
Para cada semente sem item na coleção, o comando SHALL procurar o DOI entre os itens da
biblioteca da coleção de sementes, um pedido por semente, e casar pelo DOI normalizado, como a
leitura casa semente e item. Exatamente um item SHALL ser acrescentado à coleção, sem apagar
outra coleção do item. Mais de um item com o DOI MUST ficar como pendência, sem escolha.

#### Scenario: Item já na biblioteca
- **WHEN** uma semente tem DOI de um item que está na biblioteca e fora da coleção de sementes
- **THEN** com `--gravar`, o item passa a estar também na coleção de sementes, e nenhum item novo é criado

#### Scenario: Dois itens com o mesmo DOI
- **WHEN** a biblioteca tem dois itens com o DOI da semente
- **THEN** a semente fica como pendência, com as chaves dos dois itens, e nenhum é acrescentado nem criado

#### Scenario: Resultado da busca com DOI diferente
- **WHEN** a busca devolve um item cujo DOI normalizado não é o da semente
- **THEN** o item não conta como achado
