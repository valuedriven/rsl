# arquivos-do-protocolo Specification

## Purpose
Guardar o protocolo de busca em arquivos TOML por entidade da revisão, cada um com esquema
declarado na gramática, sem que a forma de um documento Markdown seja contrato do leitor.

## Requirements

### Requirement: Arquivo do protocolo fora do esquema reprova
Cada arquivo do protocolo SHALL seguir o esquema da gramática: tabelas, campos, tipo e
exigência. TOML inválido, tabela ou campo desconhecido, campo exigido ausente ou de tipo
errado MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando o arquivo pela chave, a tabela, o
identificador do item quando houver e o campo.

#### Scenario: Campo desconhecido
- **WHEN** um critério de `[protocolo] criterios` traz o campo `peso`
- **THEN** a leitura reprova, nomeando `[protocolo] criterios`, o critério e `peso`

#### Scenario: Campo exigido ausente
- **WHEN** uma expressão de `[protocolo] expressoes` não traz `composicao`
- **THEN** a leitura reprova, nomeando a expressão e o campo

### Requirement: Quadro terminológico por faceta e idioma
O arquivo de `[protocolo] controle_terminologico` SHALL trazer, por faceta da tabela de
facetas, um quadro com as linhas `livre`, `descritores` e `relacionados`, cada uma com uma
lista de termos por idioma, e a tabela dos instrumentos de controle terminológico (sigla,
instrumento, modo, caminho, idiomas, facetas). O conteúdo SHALL ser o da tabela de controle
terminológico e o da tabela de instrumentos, sem acréscimo. Os idiomas do projeto SHALL ser
os declarados nos quadros, o mesmo conjunto em todas as facetas.

#### Scenario: Quadro atual
- **WHEN** o quadro da faceta dos artefatos de representação e organização do conhecimento traz
  `livre.pt = ["vocabulário controlado", "esquema de classificação", "thesaurus"]`
- **THEN** os três termos são lidos como termos livres em `pt` dessa faceta, cada um em separado

### Requirement: Quadro terminológico fora da forma reprova
MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a faceta: quadro ausente ou repetido, faceta
fora da tabela de facetas, linha ausente, idioma divergente entre facetas e campo de decisão
sobre termo, que pertence a `[protocolo] termos`.

#### Scenario: Faceta sem quadro
- **WHEN** a tabela de facetas declara a faceta dos fatores situacionais e não há quadro para ela
- **THEN** a leitura reprova, nomeando essa faceta

#### Scenario: Decisão no quadro
- **WHEN** um quadro traz `aceite = true`
- **THEN** a leitura reprova, nomeando a faceta e o campo, e dizendo que a decisão fica em
  `[protocolo] termos`

#### Scenario: Idioma divergente
- **WHEN** o quadro da faceta dos fatores situacionais declara só `pt` e `en` e os demais `pt`,
  `en` e `es`
- **THEN** a leitura reprova, nomeando essa faceta e os idiomas divergentes

### Requirement: Prosa do protocolo é texto humano
Os campos de texto declarados como prosa na gramática (explicação da estrutura da questão,
notas operacionais das expressões, ordem e via das bases, acervos, regras do conjunto-semente,
ordem e regra de decisão da escada, orientação de extração) SHALL ser lidos como texto. O
leitor MUST NOT extrair deles parâmetro, salvo a conferência de que os trechos que aplicam os
parâmetros de qualidade citam o parâmetro pelo nome, sem repetir o valor. Campo de prosa
opcional ausente MUST NOT reprovar.

#### Scenario: Notas operacionais com percentual
- **WHEN** a nota operacional da expressão geral traz "15%"
- **THEN** nenhum parâmetro é lido da nota, e a conferência dos trechos que remetem aos
  parâmetros reprova, como hoje

#### Scenario: Sem notas operacionais
- **WHEN** `[protocolo] expressoes` não traz notas operacionais
- **THEN** a leitura aprova

### Requirement: Decisões sobre termos fora do quadro
O arquivo de `[protocolo] termos` SHALL guardar as decisões do pesquisador sobre cada termo
do quadro, no esquema de `gestao-dos-termos`, e MUST NOT trazer lista de termos por linha do
quadro. A sincronia entre os dois arquivos SHALL ser a de `termos validar --gravar`.

#### Scenario: Termo novo no quadro
- **WHEN** o pesquisador acrescenta um termo à lista `relacionados.en` do quadro da faceta do
  domínio educacional
- **THEN** `termos validar --gravar` cria a tabela vazia do termo em `[protocolo] termos`, sem
  alterar `[protocolo] controle_terminologico`

### Requirement: Protocolo lido dos arquivos por entidade
O protocolo SHALL ser lido dos arquivos das chaves `[protocolo] geral`, `questoes`,
`controle_terminologico`, `expressoes`, `criterios`, `revocacao`, `fontes`, `procedimentos`,
`instrumentos` e `analise`, todos TOML. Arquivo ausente MUST terminar com CONFIGURACAO,
nomeando a chave e o caminho. Todo subcomando que lê o protocolo SHALL conferir os dez
arquivos pelo esquema, inclusive os que ele não usa.

#### Scenario: Protocolo do projeto lido dos dez arquivos
- **WHEN** a configuração aponta os dez arquivos e eles estão na forma da gramática
- **THEN** `projeto mostrar --configuracao` exibe os parâmetros do protocolo, sem reprovação

#### Scenario: Chave desconhecida em [protocolo]
- **WHEN** a configuração traz, em `[protocolo]`, chave que não está no esquema
- **THEN** qualquer subcomando sai com CONFIGURACAO, nomeando a chave como desconhecida e as
  chaves do esquema

#### Scenario: Arquivo do protocolo ausente
- **WHEN** o arquivo de `[protocolo] analise` não existe
- **THEN** o subcomando sai com CONFIGURACAO, nomeando a chave e o caminho

#### Scenario: Informações gerais fora do esquema
- **WHEN** `[protocolo] geral` traz um campo desconhecido
- **THEN** `protocolo validar` sai com PROTOCOLO_ILEGIVEL, nomeando `[protocolo] geral`, a
  tabela e o campo

#### Scenario: Análise em Markdown
- **WHEN** `[protocolo] analise` aponta um arquivo que não é TOML
- **THEN** a leitura do protocolo sai com PROTOCOLO_ILEGIVEL, nomeando `[protocolo] analise`

#### Scenario: Conferência do esquema desligada
- **WHEN** a conferência de `[protocolo] geral` pelo esquema é desligada no autoteste
- **THEN** o caso do campo desconhecido falha

### Requirement: Classe obrigatória das expressões
Cada expressão de `[protocolo] expressoes` SHALL trazer `classe`, com o valor `geral` ou
`complementar`. Expressão sem `classe`, ou com valor fora desse domínio, MUST reprovar a leitura
com PROTOCOLO_ILEGIVEL, nomeando a expressão e o domínio. `projeto mostrar --gramatica` SHALL
exibir o campo e o seu domínio no grupo de `[protocolo] expressoes`.

#### Scenario: Expressão sem classe
- **WHEN** uma expressão de `[protocolo] expressoes` não traz `classe`
- **THEN** a leitura reprova, nomeando a expressão e os valores `geral` e `complementar`

#### Scenario: Classe fora do domínio
- **WHEN** uma expressão traz `classe = "controle"`
- **THEN** a leitura reprova, nomeando a expressão, o valor e o domínio
