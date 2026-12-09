## MODIFIED Requirements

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
- **THEN** `documentos validar` reprova a dessincronia, nomeando a tabela, e `termos validar
  --gravar` a retira

#### Scenario: Exceção usada só num subconjunto
- **WHEN** o subconjunto `STR1b` da ERIC traz `ontology engineering`, en, que é termo do
  quadro fora da STR e declara `contagem = "nao_contavel"`
- **THEN** a contagem vale para o subconjunto, e a tabela não é tratada como sobra

#### Scenario: Palavra repetida
- **WHEN** `[[palavras]]` declara duas vezes `education`, en
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a palavra e o idioma

### Requirement: Forma gerada visível antes da gravação
Toda forma produzida pela regra ou pela exceção SHALL aparecer no ensaio de `base gerar`,
por base, faceta e idioma, com a indicação de origem: `regra`, `termo` (exceção do termo) ou
`palavra` (exceção da palavra principal, com a palavra). Assim, o pesquisador revisa as formas
antes de elas entrarem no procedimento.

#### Scenario: Ensaio lista a origem
- **WHEN** se executa `base gerar scopus` com STR1 contendo `thesaurus` e `ontology`, e
  `thesaurus` é irregular em `[[palavras]]`
- **THEN** o ensaio lista `ontologies (regra)` e `thesauri (palavra thesaurus)` em FCT1, en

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
