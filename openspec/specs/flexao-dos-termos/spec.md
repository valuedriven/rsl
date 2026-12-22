# flexao-dos-termos Specification

## Purpose

Dar a cada termo da STR as suas formas de número, por regra regular de pt, en e es e por
exceção declarada pelo pesquisador, sem adivinhar a flexão que a regra não decide, para que o
plural explícito de uma base seja completo por construção.

## Requirements

### Requirement: Plural por regra regular
Para cada termo de um idioma com plural explícito, a flexão SHALL produzir o plural pela
regra regular do idioma. Em en, flexiona-se a última palavra. Em pt e es, flexionam-se a
primeira palavra e as que a seguem até a primeira preposição, artigo ou contração. O
plural SHALL ter a grafia do idioma, inclusive o acento que a flexão retira ou acrescenta.

#### Scenario: Locução em inglês
- **WHEN** a STR da faceta das práticas do processo de ensino-aprendizagem tem `teaching strategy`
- **THEN** a flexão produz `teaching strategies`

#### Scenario: Locução em português com preposição
- **WHEN** a STR da faceta das práticas do processo de ensino-aprendizagem tem `estratégia de ensino`
- **THEN** a flexão produz `estratégias de ensino`

#### Scenario: Substantivo e adjetivo em português
- **WHEN** a STR da faceta das práticas do processo de ensino-aprendizagem tem `prática pedagógica`
- **THEN** a flexão produz `práticas pedagógicas`

#### Scenario: Acento retirado em espanhol
- **WHEN** a STR da faceta dos fatores situacionais tem `situación de uso`
- **THEN** a flexão produz `situaciones de uso`

### Requirement: Flexão indecidível reprova
A palavra cuja terminação a regra não decide sem ambiguidade MUST reprovar a geração da STR
(`geracao-das-strings`) e a geração do procedimento que a usa com plural explícito, nomeando
o termo, o idioma e a terminação. São exemplos o -ão do português, o -s final sem acento, o
-f do inglês, a palavra de classe adjetiva e o termo com conjunção. A reprovação vale até
haver exceção declarada para o termo. A flexão MUST NOT escolher uma das formas possíveis.

#### Scenario: Terminação em -ão
- **WHEN** a STR da faceta dos artefatos de representação e organização do conhecimento tem `classificação facetada` e não há exceção para o termo
- **THEN** `buscas gerar` reprova, nomeando `classificação facetada`, pt e `-ão`, e não
  grava

#### Scenario: Adjetivo isolado
- **WHEN** a STR da faceta do domínio educacional tem `educational` e não há exceção para o termo
- **THEN** `buscas gerar` reprova, nomeando `educational`, en e a classe adjetiva

#### Scenario: Adjetivo isolado em português
- **WHEN** a STR da faceta do domínio educacional tem `educacional` em pt e não há exceção para o termo
- **THEN** `buscas gerar` reprova, nomeando `educacional`, pt e a classe adjetiva; o
  adjetivo que segue o núcleo numa locução (`modelo conceitual`) não é recusado

#### Scenario: Indecidível na geração da STR
- **WHEN** o quadro da faceta dos artefatos de representação e organização do conhecimento traz `classificação facetada` e não há exceção para o termo
- **THEN** `expressoes gerar` reprova, nomeando `classificação facetada`, pt e `-ão`, antes de
  qualquer base ser composta

### Requirement: Exceções declaradas pelo pesquisador
As exceções de flexão SHALL ser as contagens declaradas no arquivo de termos
(`gestao-dos-termos`), localizado por `[protocolo] termos`, por termo (`[[termos]]`) ou pela
palavra principal da locução (`[[palavras]]`). Cada uma é de um de três tipos: `irregular`,
com as formas de plural; `nao_contavel`, sem plural; ou `vetada`, com a forma que a regra
produziria e que não se usa. Toda exceção SHALL ter `origem`, que é a fonte ou a decisão que a
sustenta. A exceção prevalece sobre a regra, e a do termo prevalece sobre a da palavra. Onde
outra capacidade cita o "arquivo de exceções", isso designa essas contagens.

#### Scenario: Plural irregular
- **WHEN** o termo `thesaurus`, en, declara `contagem = "irregular"`, com `thesauri` e
  `thesauruses`
- **THEN** a flexão de `thesaurus` produz essas duas formas, e nenhuma outra

#### Scenario: Não contável
- **WHEN** `[[palavras]]` declara `education`, en, `nao_contavel`
- **THEN** `education` e as locuções com essa palavra principal entram no bloco sem plural, e
  a conferência não as aponta como termo só no singular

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
- **WHEN** o subconjunto específico da ERIC para a faceta dos artefatos de representação e organização do conhecimento traz `ontology engineering`, en, que é termo do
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
- **WHEN** se executa `buscas gerar --base scopus` com a STR da faceta dos artefatos de representação e organização do conhecimento contendo `thesaurus` e `ontology`, e
  `thesaurus` é irregular em `[[palavras]]`
- **THEN** o ensaio lista `ontologies (regra)` e `thesauri (palavra thesaurus)` na faceta dos artefatos de representação e organização do conhecimento, en

### Requirement: Autoteste prova a flexão
O autoteste SHALL verificar a regra sobre os pares dos cenários. SHALL também provar que a
terminação indecidível reprova sem exceção e passa com ela, que a exceção sem `origem` dá
PROTOCOLO_ILEGIVEL, que a exceção `nao_contavel` cala a reprovação de termo só no singular, e
que a exceção da palavra alcança a locução e cede à do termo. Cada caso MUST falhar com a
regra ou a conferência correspondente desligada.

#### Scenario: Indecidível sem a guarda
- **WHEN** a reprovação da flexão indecidível é desligada
- **THEN** o caso da terminação em -ão falha

#### Scenario: Palavra sem alcance
- **WHEN** o alcance da palavra principal é desligado
- **THEN** o caso de `adult education` com `education` não contável falha
