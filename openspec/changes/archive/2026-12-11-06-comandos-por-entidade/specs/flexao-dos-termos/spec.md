## MODIFIED Requirements

### Requirement: Flexão indecidível reprova
A palavra cuja terminação a regra não decide sem ambiguidade MUST reprovar a geração do
procedimento que a usa com plural explícito, nomeando o termo, o idioma e a terminação. São
exemplos o -ão do português, o -s final sem acento, o -f do inglês, a palavra de classe
adjetiva e o termo com conjunção. A reprovação vale até haver exceção declarada para o
termo. A flexão MUST NOT escolher uma das formas possíveis.

#### Scenario: Terminação em -ão
- **WHEN** a STR1 tem `classificação facetada` e não há exceção para o termo
- **THEN** `buscas gerar` reprova, nomeando `classificação facetada`, pt e `-ão`, e não
  grava

#### Scenario: Adjetivo isolado
- **WHEN** a STR2 tem `educational` e não há exceção para o termo
- **THEN** `buscas gerar` reprova, nomeando `educational`, en e a classe adjetiva

#### Scenario: Adjetivo isolado em português
- **WHEN** a STR2 tem `educacional` em pt e não há exceção para o termo
- **THEN** `buscas gerar` reprova, nomeando `educacional`, pt e a classe adjetiva; o
  adjetivo que segue o núcleo numa locução (`modelo conceitual`) não é recusado

### Requirement: Exceção inválida reprova
Exceção sem `origem`, com tipo fora do domínio, com `formas` incoerentes com o tipo ou
repetida para o mesmo termo ou palavra e idioma MUST reprovar com PROTOCOLO_ILEGIVEL,
nomeando a tabela e o campo. Exceção de termo fora do quadro não existe, porque a tabela do
termo sai com ele na sincronização (`gestao-dos-termos`). A tabela que sobra antes da
sincronização reprova como dessincronia.

#### Scenario: Exceção sem origem
- **WHEN** uma tabela do arquivo de termos declara `contagem` sem `origem`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a tabela e o campo

#### Scenario: Exceção órfã
- **WHEN** o arquivo de termos tem a tabela de `practice`, en, com contagem, e o termo não está
  no quadro
- **THEN** `protocolo validar --termos` reprova a dessincronia, nomeando a tabela, e `termos validar
  --gravar` a retira

#### Scenario: Exceção usada só num subconjunto
- **WHEN** o subconjunto `STR1b` da ERIC traz `ontology engineering`, en, que é termo do
  quadro fora da STR e declara `contagem = "nao_contavel"`
- **THEN** a contagem vale para o subconjunto, e a tabela não é tratada como sobra

#### Scenario: Palavra repetida
- **WHEN** `[[palavras]]` declara duas vezes `education`, en
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a palavra e o idioma

### Requirement: Forma gerada visível antes da gravação
Toda forma produzida pela regra ou pela exceção SHALL aparecer no ensaio de `buscas gerar`,
por base, faceta e idioma, com a indicação de origem: `regra`, `termo` (exceção do termo) ou
`palavra` (exceção da palavra principal, com a palavra). Assim, o pesquisador revisa as formas
antes de elas entrarem no procedimento.

#### Scenario: Ensaio lista a origem
- **WHEN** se executa `buscas gerar --base scopus` com STR1 contendo `thesaurus` e `ontology`, e
  `thesaurus` é irregular em `[[palavras]]`
- **THEN** o ensaio lista `ontologies (regra)` e `thesauri (palavra thesaurus)` em FCT1, en
