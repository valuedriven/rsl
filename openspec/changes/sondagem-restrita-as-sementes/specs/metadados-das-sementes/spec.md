## RENAMED Requirements

- FROM: `### Requirement: Composição da executada no ensaio`
- TO: `### Requirement: Composição da executada e da sonda no ensaio`
- FROM: `### Requirement: Cobertura lexical das sementes pelas facetas âncora`
- TO: `### Requirement: Cobertura lexical em dry run pelas facetas âncora`

## MODIFIED Requirements

### Requirement: Comandos de análise não consultam o Zotero
Todo subcomando que usa sementes, exceto `sementes sincronizar`, SHALL ler
os dados do Zotero só da cópia em `[dados] zotero`, sem acesso à rede, e SHALL imprimir a
data e hora da cópia lida.

#### Scenario: Sem rede
- **WHEN** se executa `recuperacao medir` sem acesso à rede e com a cópia presente
- **THEN** a medição termina normalmente e informa a data da cópia usada

#### Scenario: Cópia ausente
- **WHEN** o arquivo de `[dados] zotero` não existe
- **THEN** o subcomando sai com o código DADOS e a mensagem indica `sementes sincronizar --gravar`

### Requirement: Ensaio seco por campo
`cobertura ensaiar` SHALL procurar os termos de cada faceta no título, nas palavras-chave e
no resumo de cada semente, por frase inteira e sem distinguir acento nem caixa, e imprimir
cada termo encontrado com o campo onde apareceu. O comando MUST NOT gravar arquivo.

#### Scenario: Termo só no resumo
- **WHEN** o termo `ontology` da FCT1 aparece no resumo e não aparece no título
- **THEN** o ensaio imprime `ontology` na FCT1 dessa semente com a marca do resumo

#### Scenario: Nada gravado
- **WHEN** se executa `cobertura ensaiar`
- **THEN** nenhum arquivo do projeto é criado ou alterado

### Requirement: Composição da executada e da sonda no ensaio
`cobertura ensaiar` SHALL relatar, para a expressão executada e para a sonda, cada uma com a
composição de facetas declarada no protocolo, quantas sementes a satisfazem só pelo título e
quantas pelos três campos juntos, com a lista das que não a satisfazem. O relato SHALL dizer
que é dry run sobre a cópia do Zotero, que as palavras-chave vêm da OpenAlex, e não da base,
e que a composição ignora a proximidade e os campos que cada base indexa.

#### Scenario: Contagem nos dois níveis
- **WHEN** o ensaio termina
- **THEN** a saída traz as duas contagens da executada e as duas da sonda, cada uma com o
  total de sementes, e a ressalva sobre a origem das palavras-chave

#### Scenario: Sonda do protocolo atual
- **WHEN** o protocolo declara a EB5 como sonda, com a composição STR1 AND STR2
- **THEN** o ensaio imprime a composição da EB5 ao lado da composição da EB4, lida do
  protocolo, e não fixada no código

#### Scenario: Semente que só a sonda alcança
- **WHEN** uma semente satisfaz a composição da sonda e não a da executada
- **THEN** o ensaio a lista entre as que a executada não alcança, e a lista indica as facetas
  da executada sem termo na semente

### Requirement: Campo ausente não é termo ausente
Quando a cópia não traz resumo ou palavras-chave de uma semente, `cobertura ensaiar` SHALL
marcar o campo como ausente para essa semente, separado do resultado sem termo.

#### Scenario: Semente sem resumo
- **WHEN** o item de uma semente não tem resumo
- **THEN** o ensaio marca "resumo ausente" para a semente, e a falta de termo no resumo não se apresenta como resultado

### Requirement: Faceta alinhada sem termo
`cobertura ensaiar` SHALL listar, para cada semente, as facetas presentes em
`alinhamento_facetas` sem nenhum termo da faceta em campo algum, como indício de lacuna de
vocabulário.

#### Scenario: Indício de lacuna
- **WHEN** a semente tem a FCT3 no alinhamento e nenhum termo da FCT3 no título, nas palavras-chave ou no resumo
- **THEN** o ensaio lista a FCT3 dessa semente como faceta alinhada sem termo

### Requirement: Cobertura lexical em dry run pelas facetas âncora
`cobertura ensaiar` SHALL imprimir, sob o rótulo "cobertura lexical (dry run)", para cada faceta âncora e para a conjunção de todas as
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
  sobre a cópia do Zotero, que não é a recuperação das sementes de `recuperacao medir`,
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
