## MODIFIED Requirements

### Requirement: Registro por termo em TOML
O registro de consultas SHALL ser um único TOML, no caminho de `[execucao] consultas`, com uma
tabela `[[termos]]` por termo do quadro, identificada por `faceta`, `idioma` e
`termo_informado`. Os campos SHALL ser só os do script, nesta ordem: `consultado_em`,
`origem_da_consulta`, `termos_localizados`, `termo_recomendado` e `recomendacao`.
`origem_da_consulta` SHALL ser escrito pelo script (`"automática"`) ou pelo pesquisador
(`"manual"`, só no termo interrompido, que é o único caso em que o pesquisador escreve neste
registro). Os campos de decisão do pesquisador (`recusa_padronizacao`, `termo_adotado` e
`aceite_ReT`) SHALL ficar no arquivo de termos (`gestao-dos-termos`). Onde outro requisito
desta capacidade cita esses campos "no registro", eles são lidos do arquivo de termos.
`aceite_ReT` SHALL ser booleano ou ausente, e a ausência significa sem decisão. Campo de
decisão no registro de consultas, campo desconhecido, campo retirado (`instrumento`,
`termo_encontrado`, `encontrados`), identificação ausente ou chave repetida MUST reprovar,
nomeando a tabela.

#### Scenario: Termo com descritor
- **WHEN** `teaching methods` (FCT3, en) foi consultado e a UNESCO o devolveu como preferido
- **THEN** a tabela do registro de consultas traz `termos_localizados = ["Teaching methods
  (unesco)"]`, `recomendacao = "descritor"`, `termo_recomendado = "Teaching methods"`,
  `consultado_em` e `origem_da_consulta = "automática"`, e o arquivo de termos traz a tabela
  do termo sem `aceite_ReT`

#### Scenario: Termo aguardando consulta
- **WHEN** um termo do quadro ainda não foi consultado
- **THEN** a tabela existe só com `faceta`, `idioma` e `termo_informado`, e a ausência de
  `consultado_em` significa "aguardando consulta"

#### Scenario: Mesma forma em dois idiomas
- **WHEN** `ontologia` consta da FCT1 em `pt` e em `es`
- **THEN** há duas tabelas, uma por idioma, e nenhuma reprova por chave repetida

#### Scenario: Layout anterior migrado
- **WHEN** uma tabela traz `termo`, `termos_recomendados` e `parecer_ReT = "ok"`
- **THEN** a leitura do registro de consultas reprova, nomeando `termos migrar`, e a migração
  os aceita como `termo_informado`, `termos_localizados` e `aceite_ReT = true`, este no
  arquivo de termos

#### Scenario: Nome antigo e nome novo juntos
- **WHEN** a mesma tabela traz `termo` e `termo_informado`
- **THEN** a leitura reprova, nomeando a tabela e os dois nomes

#### Scenario: Decisão no registro de consultas
- **WHEN** uma tabela do registro de consultas traz `aceite_ReT`
- **THEN** a leitura reprova, nomeando a tabela e dizendo que o campo fica no arquivo de
  termos

#### Scenario: Campo desconhecido
- **WHEN** uma tabela traz `decisao_ReT`
- **THEN** a leitura reprova, nomeando a tabela e o campo

#### Scenario: Formato anterior
- **WHEN** o arquivo traz tabelas `[[decisoes]]`
- **THEN** a leitura reprova, dizendo que o registro passou a ser por termo em `[[termos]]`

### Requirement: Registro sincronizado com o quadro
O registro de consultas SHALL ter exatamente uma tabela por termo do quadro corrente, sem
termo a mais nem a menos. `termos validar --gravar` SHALL regravá-lo a partir do quadro, sem
revalidar os termos já registrados e preservando os campos das chaves que permanecem. Na mesma
gravação, de modo atômico, SHALL sincronizar o arquivo de termos (`gestao-dos-termos`). As
células pendentes de idioma são consultadas pelo requisito "Sugestão dos instrumentos para
célula pendente". `termos buscar --gravar` SHALL gravar o registro sincronizado depois da
consulta. `documentos validar` e a fase de consistência MUST reprovar o registro
dessincronizado, nomeando os termos que faltam e os que sobram, e a listagem SHALL recomendar
`termos validar --gravar` para a sincronização e `termos buscar --gravar` para a busca
efetiva. A tabela sem termo no quadro que é variante de caixa ou de número de um termo do
quadro SHALL ser relatada como tal.

#### Scenario: Termo acrescentado ao quadro
- **WHEN** o pesquisador inclui `learning design` na FCT3 em `en` e roda `termos validar --gravar`
- **THEN** as tabelas do termo são criadas no registro de consultas, aguardando consulta, e no
  arquivo de termos, vazia; nenhuma requisição é feita para ele

#### Scenario: Termo retirado do quadro
- **WHEN** o pesquisador retira `ontologias` da FCT1 em `pt` e roda `termos validar --gravar`
- **THEN** as tabelas do termo saem dos dois arquivos, com o aceite e a contagem que
  tivessem, sem histórico

#### Scenario: Registro dessincronizado
- **WHEN** o quadro foi editado e o registro não foi regravado
- **THEN** `documentos validar` reprova, nomeando cada termo ausente do registro e cada
  tabela sem termo no quadro, e `termos validar` lista a mesma divergência sob o termo, com a
  sugestão dos dois comandos

#### Scenario: Variante do termo do quadro
- **WHEN** o registro tem `taxonomias` e o quadro, `taxonomia`, na mesma faceta e idioma
- **THEN** a listagem diz que `taxonomias` é variante de `taxonomia` e que a consulta de um
  não vale para o outro

#### Scenario: Campos preservados
- **WHEN** a sincronização regrava os dois arquivos e um termo que permanece tem
  `aceite_ReT = true`
- **THEN** o aceite, a contagem e os campos do script desse termo ficam idênticos

#### Scenario: Gravação interrompida
- **WHEN** a gravação do arquivo de termos falha depois de preparado o registro de consultas
- **THEN** nenhum dos dois arquivos muda
