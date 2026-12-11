## MODIFIED Requirements

### Requirement: Cópia das sementes renovada pelas análises
Todo subcomando que usa as sementes SHALL, por padrão, ler a coleção de sementes viva do
Zotero, pela via de `[zotero] acesso`; com `--copia`, SHALL ler o instantâneo de
`[temporarios] zotero`, sem acesso à rede. O instantâneo SHALL ser produzido só pela etapa de
cópia de `sementes sincronizar --gravar`, e as análises MUST NOT criá-lo, baixá-lo ou
regravá-lo. Ausente ou ilegível o instantâneo no modo `--copia`, o subcomando MUST sair com
DADOS, nomeando `sementes sincronizar --gravar`; instantâneo de outra biblioteca ou coleção
MUST sair com DADOS, nomeando as duas. Falhando o acesso no padrão, o subcomando MUST sair com
FONTE_EXTERNA, nomeando a via e a coleção, sem nova tentativa e sem cair no instantâneo. Todos
SHALL imprimir a origem e a data e hora da leitura: a coleção viva, com via, coleção e versão,
ou o instantâneo, com via e data e hora da cópia.

#### Scenario: Sem rede
- **WHEN** se executa `protocolo validar --sementes --copia` sem acesso à rede e com o instantâneo
  presente
- **THEN** o comando termina normalmente e informa a via e a data e hora da cópia usada

#### Scenario: Cópia ausente
- **WHEN** o arquivo de `[temporarios] zotero` não existe e se executa um subcomando com
  `--copia`
- **THEN** o subcomando sai com o código DADOS e a mensagem indica `sementes sincronizar
  --gravar`

#### Scenario: Recuperação com cópia renovada
- **WHEN** o título de uma semente mudou no Zotero e o instantâneo é regravado por `sementes
  sincronizar --gravar` antes de `indicadores medir --recuperacao --copia`
- **THEN** a medição usa o título atual do instantâneo

#### Scenario: Leitura viva padrão
- **WHEN** o Zotero responde e se executa `protocolo validar --sementes` sem `--copia`
- **THEN** as sementes são lidas da coleção viva, e nenhum arquivo de `[temporarios] zotero` é
  criado ou alterado

#### Scenario: Leitura viva com Zotero indisponível
- **WHEN** o Zotero não responde e se executa um subcomando sem `--copia`
- **THEN** o subcomando sai com FONTE_EXTERNA, nomeando a via e a coleção, nada é calculado, e
  o instantâneo existente não é usado

#### Scenario: Análise não regrava o instantâneo
- **WHEN** se executa uma análise com o instantâneo presente, no padrão ou com `--copia`
- **THEN** o arquivo de `[temporarios] zotero` e o marcador permanecem como estavam

### Requirement: Pendência de dados das sementes calculada das fontes
`projeto mostrar --pendencias` SHALL relatar, por semente e sem reprovar, calculando das respostas
gravadas no cache, dos marcadores de 404 e da cópia: "sem resposta da OpenAlex (não
consultada ou interrompida)", "sem registro na OpenAlex" e "resumo ausente em todas as
fontes", esta com a indicação de que o pesquisador preenche o resumo no Zotero. As pendências
que dependem da OpenAlex SHALL ser relatadas só quando o cache tem resultado da OpenAlex de
alguma semente; sem nenhum, só valem as calculadas da cópia.

#### Scenario: Consulta interrompida
- **WHEN** a consulta à OpenAlex foi interrompida antes do DOI de uma semente
- **THEN** `projeto mostrar --pendencias` relata a semente como sem resposta da OpenAlex, e não como sem registro nem como sem resumo

#### Scenario: Último recurso
- **WHEN** nem a OpenAlex, nem o Crossref, nem o item do Zotero trazem resumo para uma semente
- **THEN** `projeto mostrar --pendencias` relata "resumo ausente em todas as fontes", indicando o preenchimento no Zotero pelo pesquisador

#### Scenario: Cache das respostas ausente
- **WHEN** o cache de `[temporarios] metadados` não tem resultado da OpenAlex de semente nenhuma e o
  item do Zotero de uma semente tem resumo
- **THEN** `projeto mostrar --pendencias` não relata pendência da OpenAlex para semente nenhuma, nem
  pendência de resumo para essa semente

### Requirement: Ensaio seco por campo
`termos ensaiar` SHALL procurar os termos de cada faceta no título, nas palavras-chave e
no resumo de cada semente, por frase inteira e sem distinguir acento nem caixa, e imprimir
cada termo encontrado com o campo onde apareceu. O comando MUST NOT gravar arquivo.

#### Scenario: Termo só no resumo
- **WHEN** o termo `ontology` da FCT1 aparece no resumo e não aparece no título
- **THEN** o ensaio imprime `ontology` na FCT1 dessa semente com a marca do resumo

#### Scenario: Nada gravado
- **WHEN** se executa `termos ensaiar`
- **THEN** nenhum arquivo do projeto é criado ou alterado

### Requirement: Composição da executada e da expressão de controle no ensaio
`termos ensaiar` SHALL relatar, para a expressão executada e para a expressão de controle, cada uma com a
composição de facetas declarada no protocolo, quantas sementes a satisfazem só pelo título e
quantas pelos três campos juntos, com a lista das que não a satisfazem. O relato SHALL dizer
que é dry run sobre a cópia do Zotero, que as palavras-chave vêm da OpenAlex, e não da base,
e que a composição ignora a proximidade e os campos que cada base indexa.

#### Scenario: Contagem nos dois níveis
- **WHEN** o ensaio termina
- **THEN** a saída traz as duas contagens da executada e as duas da expressão de controle, cada uma com o
  total de sementes, e a ressalva sobre a origem das palavras-chave

#### Scenario: Expressão de controle do protocolo atual
- **WHEN** o protocolo declara a EB5 como expressão de controle, com a composição STR1 AND STR2
- **THEN** o ensaio imprime a composição da EB5 ao lado da composição da EB4, lida do
  protocolo, e não fixada no código

#### Scenario: Semente que só a expressão de controle alcança
- **WHEN** uma semente satisfaz a composição da expressão de controle e não a da executada
- **THEN** o ensaio a lista entre as que a executada não alcança, e a lista indica as facetas
  da executada sem termo na semente

### Requirement: Campo ausente não é termo ausente
Quando a cópia não traz resumo ou palavras-chave de uma semente, `termos ensaiar` SHALL
marcar o campo como ausente para essa semente, separado do resultado sem termo.

#### Scenario: Semente sem resumo
- **WHEN** o item de uma semente não tem resumo
- **THEN** o ensaio marca "resumo ausente" para a semente, e a falta de termo no resumo não se apresenta como resultado

### Requirement: Faceta alinhada sem termo
`termos ensaiar` SHALL listar, para cada semente, as facetas presentes em
`alinhamento_facetas` sem nenhum termo da faceta em campo algum, como indício de lacuna de
vocabulário.

#### Scenario: Indício de lacuna
- **WHEN** a semente tem a FCT3 no alinhamento e nenhum termo da FCT3 no título, nas palavras-chave ou no resumo
- **THEN** o ensaio lista a FCT3 dessa semente como faceta alinhada sem termo

### Requirement: Cobertura lexical em dry run pelas facetas âncora
`termos ensaiar` SHALL imprimir, sob o rótulo "cobertura lexical (dry run)", para cada faceta âncora e para a conjunção de todas as
âncoras, o número e a proporção de sementes com ao menos um termo da STR de cada faceta
exigida no título, nas palavras-chave ou no resumo, sobre todas as sementes, e a mesma conta
restrita ao título.

#### Scenario: Âncoras do protocolo atual
- **WHEN** o protocolo declara FCT1 e FCT2 como âncoras
- **THEN** o ensaio imprime uma linha para FCT1 e uma para FCT1 AND FCT2, cada uma com
  numerador, denominador e proporção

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
