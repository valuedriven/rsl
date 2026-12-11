# arquivos-do-protocolo Specification

## Purpose
Guardar o protocolo de busca em arquivos TOML por entidade da revisão, cada um com esquema
declarado na gramática, sem que a forma de um documento Markdown seja contrato do leitor.

## Requirements

### Requirement: Protocolo de busca em arquivos por entidade
O protocolo de busca SHALL ser lido dos arquivos das chaves `[protocolo] questoes`,
`controle_terminologico`, `expressoes`, `criterios`, `revocacao`, `fontes`, `procedimentos` e
`instrumentos`, todos TOML. Arquivo ausente MUST terminar com CONFIGURACAO, nomeando a chave e
o caminho. A chave `[protocolo] busca` MUST reprovar com CONFIGURACAO, nomeando as chaves que a
substituem.

#### Scenario: Protocolo do projeto
- **WHEN** a configuração aponta os oito arquivos e eles estão na forma da gramática
- **THEN** `projeto mostrar --configuracao` exibe os mesmos parâmetros, com os mesmos valores, que o
  protocolo de busca em Markdown produzia antes da decomposição

#### Scenario: Chave antiga
- **WHEN** a configuração ainda traz `[protocolo] busca`
- **THEN** qualquer subcomando sai com CONFIGURACAO, nomeando `[protocolo] busca` e as oito
  chaves novas

#### Scenario: Arquivo ausente
- **WHEN** o arquivo de `[protocolo] criterios` não existe
- **THEN** o subcomando sai com CONFIGURACAO, nomeando a chave e o caminho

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
- **WHEN** o quadro de FCT1 traz `livre.pt = ["vocabulário controlado", "esquema de classificação", "thesaurus"]`
- **THEN** os três termos são lidos como termos livres em `pt` de FCT1, cada um em separado

### Requirement: Quadro terminológico fora da forma reprova
MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a faceta: quadro ausente ou repetido, faceta
fora da tabela de facetas, linha ausente, idioma divergente entre facetas e campo de decisão
sobre termo, que pertence a `[protocolo] termos`.

#### Scenario: Faceta sem quadro
- **WHEN** a tabela de facetas declara FCT4 e não há quadro para FCT4
- **THEN** a leitura reprova, nomeando FCT4

#### Scenario: Decisão no quadro
- **WHEN** um quadro traz `aceite = true`
- **THEN** a leitura reprova, nomeando a faceta e o campo, e dizendo que a decisão fica em
  `[protocolo] termos`

#### Scenario: Idioma divergente
- **WHEN** o quadro de FCT4 declara só `pt` e `en` e os demais `pt`, `en` e `es`
- **THEN** a leitura reprova, nomeando FCT4 e os idiomas divergentes

### Requirement: Prosa do protocolo é texto humano
Os campos de texto declarados como prosa na gramática (explicação da estrutura da questão,
notas operacionais das expressões, ordem e via das bases, acervos, regras do conjunto-semente,
ordem e regra de decisão da escada, orientação de extração) SHALL ser lidos como texto. O
leitor MUST NOT extrair deles parâmetro, salvo a conferência de que os trechos que aplicam os
parâmetros de qualidade citam o parâmetro pelo nome, sem repetir o valor. Campo de prosa
opcional ausente MUST NOT reprovar.

#### Scenario: Notas operacionais com percentual
- **WHEN** a nota operacional da EB4 traz "15%"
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
- **WHEN** o pesquisador acrescenta um termo à lista `relacionados.en` de FCT2
- **THEN** `termos validar --gravar` cria a tabela vazia do termo em `[protocolo] termos`, sem
  alterar `[protocolo] controle_terminologico`
