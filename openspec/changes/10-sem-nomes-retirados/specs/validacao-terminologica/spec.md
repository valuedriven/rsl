## ADDED Requirements

### Requirement: Registro por termo em arquivo TOML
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
decisão no registro de consultas, campo desconhecido, identificação ausente ou chave repetida MUST reprovar,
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

#### Scenario: Campo fora do conjunto no registro de consultas
- **WHEN** uma tabela do registro de consultas traz campo fora do conjunto
- **THEN** a leitura do registro de consultas reprova, nomeando a tabela e o campo
  desconhecido

#### Scenario: Campo desconhecido ao lado do campo declarado
- **WHEN** a mesma tabela traz `termo_informado` e campo fora do conjunto
- **THEN** a leitura reprova, nomeando a tabela e o campo desconhecido

#### Scenario: Decisão no registro de consultas
- **WHEN** uma tabela do registro de consultas traz `aceite_ReT`
- **THEN** a leitura reprova, nomeando a tabela e dizendo que o campo fica no arquivo de
  termos

#### Scenario: Campo desconhecido
- **WHEN** uma tabela traz `decisao_ReT`
- **THEN** a leitura reprova, nomeando a tabela e o campo

#### Scenario: Tabela fora do esquema do registro
- **WHEN** o arquivo traz tabelas `[[inexistente]]`
- **THEN** a leitura reprova, dizendo que o registro é por termo em `[[termos]]`

### Requirement: Origem exigida com a consulta
A presença de `origem_da_consulta` sem `consultado_em` MUST reprovar com DADOS, nomeando a
tabela. `consultado_em` sem `origem_da_consulta` MUST reprovar do mesmo modo. A sincronização SHALL preservar o campo.

#### Scenario: Origem sem consulta
- **WHEN** uma tabela traz `origem_da_consulta` e não traz `consultado_em`
- **THEN** a leitura reprova com DADOS, nomeando a tabela

#### Scenario: Consulta sem origem
- **WHEN** uma tabela traz `consultado_em` e não traz `origem_da_consulta`
- **THEN** a leitura reprova com DADOS, nomeando a tabela

#### Scenario: Sincronização
- **WHEN** o registro é sincronizado com o quadro
- **THEN** `origem_da_consulta` da tabela que permanece é preservada

## REMOVED Requirements

### Requirement: Registro por termo em TOML
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Registro por termo em arquivo TOML», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Origem exigida com consulta
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Origem exigida com a consulta», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Reconsulta da tabela anterior ao casamento pela forma base
**Reason**: vale o estado atual; o histórico fica no git.
**Migration**: nenhuma; a reconsulta de um termo continua sendo ato do pesquisador, apagando os campos do script.
