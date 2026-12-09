## MODIFIED Requirements

### Requirement: Instrumentos por faceta, lidos da seção do protocolo
Os instrumentos de validação SHALL ser lidos de "Instrumentos para controle terminológico",
em `[protocolo] controle_terminologico`, uma entrada `[[instrumentos]]` por instrumento, com
`sigla`, `instrumento`, `modo`, `caminho`, `idiomas` e `facetas`. As facetas de cada
instrumento são as do campo `facetas`, uma lista. O código MUST NOT fixar instrumento por idioma nem por faceta.

#### Scenario: Faceta com vários instrumentos
- **WHEN** o arquivo declara FCT2 nas entradas de `unesco`, `eric` e `brased`
- **THEN** os termos de FCT2 são planejados para esses três instrumentos

#### Scenario: Instrumento retirado do protocolo
- **WHEN** uma faceta deixa de constar do campo `facetas` de um instrumento
- **THEN** nenhum termo dessa faceta é planejado para validação nele

#### Scenario: Seção ausente ou faceta sem linha
- **WHEN** a tabela não existe ou uma faceta do quadro não consta do campo `facetas` de nenhum
  instrumento
- **THEN** a conferência reprova, nomeando a faceta, e nenhum instrumento padrão é presumido

#### Scenario: Faceta inexistente na coluna FCTs
- **WHEN** o campo `facetas` traz `FCT4s` ou outra grafia que não é faceta do protocolo
- **THEN** a leitura reprova, nomeando o instrumento e o valor

### Requirement: Gravação aplica as ações sobre o quadro
`termos validar --gravar` SHALL aplicar ao quadro, em `[protocolo] controle_terminologico`, a substituição do termo pelo
`termo_adotado`, na mesma lista, e a mudança do termo para o fim da lista da linha
esperada. Na substituição, a tabela do registro SHALL ser transferida ao termo adotado, sem
nova consulta. As STRs SHALL ser regeneradas na mesma gravação, e só os valores alterados mudam, nos arquivos do protocolo.

#### Scenario: Mudança de linha
- **WHEN** `teaching` está em "Termo livre" com `aceite_ReT = true` + `descritor`
- **THEN** o `--gravar` o leva para o fim da lista `en` de `descritores` de FCT2, a STR2 é
  regenerada, e `documentos validar` deixa de reprovar o termo

#### Scenario: Substituição com transferência
- **WHEN** `vocabulário controlado` tem `aceite_ReT = true` e `termo_adotado =
  "vocabulários controlados"`
- **THEN** o quadro passa a trazer `vocabulários controlados` no lugar, e a tabela dele no
  registro mantém `consultado_em` e o aceite, com `termo_adotado` vazio, sem nova consulta
