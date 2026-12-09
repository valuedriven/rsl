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

### Requirement: Manifesto na falha de fonte externa
Quando a consulta dos termos pendentes do `termos buscar --gravar` for interrompida por fonte
externa, o comando SHALL gravar, sob `[temporarios] pasta`, um arquivo Markdown
`consulta_manual_termos_<AAAAMMDD-HHMMSS>.md`, antes de terminar com FONTE_EXTERNA. O arquivo
MUST ser passivo: nenhuma requisição nova, nenhuma nova tentativa e nenhum navegador aberto; o
código de saída MUST continuar FONTE_EXTERNA. Somente o `termos buscar --gravar` grava esse
manifesto.

#### Scenario: Falha no terceiro termo
- **WHEN** o terceiro termo falha por erro de rede e os dois primeiros já foram gravados
- **THEN** o manifesto é gravado, nenhuma quarta requisição é feita, os dois primeiros
  continuam gravados e o comando termina com FONTE_EXTERNA

#### Scenario: Nenhuma falha
- **WHEN** todos os termos pendentes são consultados sem falha
- **THEN** nenhum manifesto é gravado

#### Scenario: Plano sem gravação
- **WHEN** `termos buscar` é executado sem `--gravar`
- **THEN** nenhuma requisição é feita e nenhum manifesto é gravado

#### Scenario: Outro comando que consulta
- **WHEN** `termos validar --gravar` ou `versoes validar` falha por fonte externa
- **THEN** nenhum manifesto de consulta manual é gravado

### Requirement: Falha ao gravar o manifesto
Se o manifesto não puder ser gravado, o comando SHALL terminar com FONTE_EXTERNA, nomear a causa
original e a falha ao gravar o arquivo, sem mascarar o erro original.

#### Scenario: Arquivo não pode ser gravado
- **WHEN** o arquivo não pode ser criado em `[temporarios] pasta`
- **THEN** o comando termina com FONTE_EXTERNA, nomeia a causa original e a falha do manifesto,
  e o registro já gravado permanece

### Requirement: Planilha de validação nomeada pela configuração
O caminho e o nome do arquivo de termos e do registro de consultas terminológicas SHALL vir
do `config.toml`, em `[protocolo] termos` e `[execucao] consultas`.

#### Scenario: Arquivo de decisões
- **WHEN** a configuração é a do projeto
- **THEN** a decisão sobre o termo, com o aceite do ReT, fica no arquivo de termos
  (`controle_terminologico.toml`), e a recomendação, no registro de consultas
  (`consultas_terminologicas.toml`)

#### Scenario: Caminho alterado
- **WHEN** o pesquisador muda `[protocolo] termos` ou `[execucao] consultas`
- **THEN** o comando seguinte usa o caminho novo, sem alteração de código, e o caminho
  antigo não é lido
