## ADDED Requirements

### Requirement: Consulta registrada na tabela do termo
O resultado da consulta de cada termo SHALL ficar na tabela `[[termos]]` do termo no arquivo
de termos (`gestao-dos-termos`), identificada por `faceta`, `idioma` e `termo`, nos campos
da consulta, nesta ordem e antes dos campos do pesquisador: `consultado_em`,
`origem_da_consulta`, `termos_localizados`, `termo_recomendado` e `recomendacao`. Não há
registro de consultas em outro arquivo. Onde outro requisito desta capacidade cita o
registro, o registro de consultas ou a tabela do termo, trata-se dessa tabela. A ausência de
`consultado_em` SHALL significar "aguardando consulta". Os campos da consulta SHALL ser
escritos pelo script, salvo na consulta manual do termo interrompido.

#### Scenario: Termo com descritor na tabela do termo
- **WHEN** `teaching methods` (FCT3, en) foi consultado e a UNESCO o devolveu como preferido
- **THEN** a tabela do termo no arquivo de termos traz `consultado_em`,
  `origem_da_consulta = "automática"`, `termos_localizados = ["Teaching methods (unesco)"]`,
  `termo_recomendado` e `recomendacao = "descritor"`, seguidos de
  `termo_adotado = ""` e `aceite_ReT = ""`

#### Scenario: Termo ainda não consultado
- **WHEN** um termo do quadro ainda não foi consultado
- **THEN** a tabela do termo não traz `consultado_em`, e a listagem o mostra aguardando
  consulta

#### Scenario: Mesma forma em dois idiomas na tabela do termo
- **WHEN** `ontologia` consta da FCT1 em `pt` e em `es`
- **THEN** há duas tabelas, uma por idioma, cada uma com a sua consulta, e nenhuma reprova por
  chave repetida

#### Scenario: Campo de nome antigo
- **WHEN** uma tabela do arquivo de termos traz `termo_informado`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a tabela e o campo como
  desconhecido

### Requirement: Consulta gravada no arquivo de termos
`termos validar --gravar` e `termos buscar --gravar` SHALL gravar os campos da consulta na
tabela do termo, depois da consulta, sem revalidar o termo já consultado e sem alterar os
campos do pesquisador, os comentários nem `[[palavras]]`. A tabela sem termo no quadro que é
variante de caixa ou de número de um termo do quadro SHALL ser relatada como tal.

#### Scenario: Consulta gravada sem tocar a decisão
- **WHEN** `termos buscar --gravar` consulta `learning design` (FCT3, en), cuja tabela traz um
  comentário e `contagem = "nao_contavel"` com `origem`
- **THEN** a tabela passa a trazer os campos da consulta, e o comentário, a contagem e a origem
  ficam byte a byte

#### Scenario: Termo já consultado não é reconsultado
- **WHEN** a tabela de `ontology` traz `consultado_em`
- **THEN** o `--gravar` não consulta o termo e não muda os campos da consulta dele, salvo o
  recálculo de `termo_recomendado`

#### Scenario: Variante do termo do quadro no arquivo de termos
- **WHEN** o arquivo de termos tem `taxonomias` e o quadro, `taxonomia`, na mesma faceta e idioma
- **THEN** a listagem diz que `taxonomias` é variante de `taxonomia` e que a consulta de um
  não vale para o outro

## MODIFIED Requirements

### Requirement: Termos localizados com o instrumento
`termos_localizados` SHALL ser uma lista de termos, cada um com o instrumento que o devolveu
entre parênteses, na forma devolvida, gravada antes de `termo_recomendado`; com recomendação,
o primeiro é o termo recomendado, e os demais vão do mais ao menos semelhante ao termo
buscado, pela grafia. Sem nada devolvido, a lista é `["sem sugestões"]`, e o script SHALL
preencher `aceite_ReT = true` quando ele estiver sem decisão e a lista for `["sem
sugestões"]`. Na tabela de termo consultado, `termo_adotado` SHALL ser gravado mesmo vazio, depois dos
campos da consulta, para o pesquisador registrar o termo de sua preferência; e, no termo que
aguarda aceite (sem decisão e com termo devolvido pela consulta), `aceite_ReT = ""` SHALL vir
logo depois dele.

#### Scenario: Termo sem sugestões
- **WHEN** nenhum instrumento devolve casamento nem sugestão para o termo consultado
- **THEN** a tabela traz `termos_localizados = ["sem sugestões"]` e `aceite_ReT = true`,
  preenchido pelo script, sem sobrescrever aceite já dado

#### Scenario: Ordem por semelhança
- **WHEN** a UNESCO sugere `Self instruction`, `Teaching method innovations` e `Teaching
  methods` para `teaching method`
- **THEN** a lista vai na ordem `Teaching methods (unesco)`, `Teaching method innovations
  (unesco)`, `Self instruction (unesco)`

#### Scenario: Campos do pesquisador visíveis
- **WHEN** um termo foi consultado e o ReT ainda não deu aceite
- **THEN** a tabela do termo no arquivo de termos traz, depois dos campos da consulta,
  `termo_adotado = ""` e `aceite_ReT = ""`, nessa ordem; o termo sem sugestões recebe só
  `termo_adotado = ""`

### Requirement: Adoção do termo recomendado com o aceite
Com `aceite_ReT = true` e `termo_adotado` vazio, `termos validar --gravar` SHALL adotar
`termo_recomendado` quando a forma dele difere da do termo pela normalização, haja
ou não `recomendacao`. A listagem sem `--gravar` SHALL anunciar o que será adotado. Com
`aceite_ReT = false` ou sem decisão, nada SHALL ser adotado. O script MUST NOT sobrescrever
`termo_adotado` preenchido.

#### Scenario: Adoção do termo recomendado
- **WHEN** o ReT preenche `aceite_ReT = true` em `técnica de enseñanza`, com `recomendacao =
  "sinônimo"` e lista começada por `Método de enseñanza (unesco)`, e deixa `termo_adotado`
  vazio
- **THEN** o `--gravar` seguinte grava `termo_adotado = "método de enseñanza"`, e a listagem
  mostra a ação de substituir o termo no quadro; termo adotado já preenchido não é
  sobrescrito

#### Scenario: Sugestão mais próxima adotada
- **WHEN** `taxonomia` tem `aceite_ReT = true`, nenhuma recomendação e a sugestão mais próxima
  `Taxonomias (unesco)`
- **THEN** `termo_recomendado` é `taxonomia`, e nada é adotado, porque a forma base da
  sugestão é a do termo

#### Scenario: Aceite falso não adota
- **WHEN** `taxonomia` tem `aceite_ReT = false` e `termo_recomendado` diferente do termo
- **THEN** nada é adotado, e o quadro mantém `taxonomia`

#### Scenario: Forma igual à do termo
- **WHEN** `ontology` tem `aceite_ReT = true`, `recomendacao = "descritor"` e a lista
  `["Ontology (unesco)"]`
- **THEN** nada é adotado, porque `termo_recomendado` é `ontology`

### Requirement: Termo recomendado calculado
`termo_recomendado` SHALL ser calculado a partir do rótulo, sem o instrumento, mais próximo do
termo entre os itens de `termos_localizados`, e gravado na forma base, quando as
regras de flexão a decidem (sem as exceções do arquivo de flexões), e em caixa baixa, preservando sigla e palavra com
maiúscula interna; onde o número é indecidível, fica o número do rótulo. Com `recomendacao`
preenchida, o rótulo SHALL ser o do primeiro item, que é o termo recomendado, ainda que a
lista traga item de consulta anterior; as sugestões por prefixo não entram no grupo. Sem
recomendação, SHALL considerar todos os itens. Sem sugestões, SHALL ser o próprio
termo. O `--gravar` SHALL recalcular e regravar o campo; `termos_localizados`
conserva a forma do instrumento.

#### Scenario: Vários itens sem recomendação
- **WHEN** `termos_localizados` traz `Teaching methods (unesco)`, `Teaching method innovations
  (unesco)` e `Self instruction (unesco)`, sem recomendação
- **THEN** `termo_recomendado` vem do item mais próximo do termo pela grafia, na
  forma base e em caixa baixa: `teaching method`

#### Scenario: Grupo da recomendação
- **WHEN** `recomendacao = "descritor"` e uma tabela anterior traz `Ontology (unesco)` seguido
  de `Ontologies (eric)`
- **THEN** `termo_recomendado` é `ontology`, e `Ontologies` não é escolhido

#### Scenario: Sem sugestões
- **WHEN** `termos_localizados = ["sem sugestões"]`
- **THEN** `termo_recomendado` é o próprio termo

### Requirement: Domínio e escrita da origem da consulta
O campo `origem_da_consulta` SHALL ter o domínio `"automática"`, `"manual"` ou vazio/ausente.
`"automática"` SHALL ser escrita pelo script em toda consulta automática; `"manual"`, pelo
pesquisador, só no termo interrompido. Valor fora do domínio MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a
tabela e o valor.

#### Scenario: Origem automática
- **WHEN** o script consulta um termo com sucesso
- **THEN** a tabela traz `consultado_em` e `origem_da_consulta = "automática"`

#### Scenario: Origem fora do domínio
- **WHEN** uma tabela traz `origem_da_consulta` com valor diferente de `"automática"`,
  `"manual"` e vazio
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a tabela e o valor

### Requirement: Planilha de validação nomeada pela configuração
O caminho e o nome do arquivo de termos, que guarda a consulta e a decisão de cada termo,
SHALL vir do `config.toml`, em `[protocolo] termos`.

#### Scenario: Arquivo de decisões
- **WHEN** a configuração é a do projeto
- **THEN** a recomendação da consulta e a decisão sobre o termo, com o aceite do ReT, ficam
  na mesma tabela do arquivo de termos (`docs/protocolo/termos.toml`)

#### Scenario: Caminho alterado
- **WHEN** o pesquisador muda `[protocolo] termos`
- **THEN** o comando seguinte usa o caminho novo, sem alteração de código, e o caminho
  antigo não é lido

## REMOVED Requirements

### Requirement: Registro por termo em arquivo TOML
**Reason**: o registro de consultas deixa de existir; a consulta passa à tabela do termo no
arquivo de termos.
**Migration**: requisitos "Consulta registrada na tabela do termo" e "Consulta gravada no
arquivo de termos"; os dados do registro atual passam ao arquivo de termos numa migração única.

### Requirement: Registro sincronizado com o quadro
**Reason**: com um só arquivo não há sincronia entre dois arquivos; a sincronia com o quadro
fica em `gestao-dos-termos`, "Arquivo de termos sincronizado com o quadro".
**Migration**: a mesma de "Registro por termo em arquivo TOML".
