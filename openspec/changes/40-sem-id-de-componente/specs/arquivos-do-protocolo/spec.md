## MODIFIED Requirements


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


### Requirement: Decisões sobre termos fora do quadro
O arquivo de `[protocolo] termos` SHALL guardar as decisões do pesquisador sobre cada termo
do quadro, no esquema de `gestao-dos-termos`, e MUST NOT trazer lista de termos por linha do
quadro. A sincronia entre os dois arquivos SHALL ser a de `termos validar --gravar`.

#### Scenario: Termo novo no quadro
- **WHEN** o pesquisador acrescenta um termo à lista `relacionados.en` do quadro da faceta do
  domínio educacional
- **THEN** `termos validar --gravar` cria a tabela vazia do termo em `[protocolo] termos`, sem
  alterar `[protocolo] controle_terminologico`
