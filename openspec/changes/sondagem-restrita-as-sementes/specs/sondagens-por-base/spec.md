## MODIFIED Requirements

### Requirement: Consultas da sondagem
Cada sondagem SHALL ter ao menos uma consulta em `[[sondagens.consultas]]`, com `papel`
(`teste` ou `controle`), `onde` (o lugar de submissão) e, de modo exclusivo, `texto` literal,
`expressao`, a referência de "Consulta por referência a uma expressão", ou só
`sementes = true`, o controle de "Consulta restrita às sementes esperadas na base". Sondagem
sem consulta, ou com papel fora do domínio, MUST reprovar a base com PROTOCOLO_ILEGIVEL. Ciclo
em `depende_de` também MUST reprovar.

#### Scenario: Ciclo de dependência
- **WHEN** a SD1 depende da SD2, e a SD2 depende da SD1
- **THEN** a leitura reprova, nomeando as duas sondagens

### Requirement: Referência inválida reprova
A leitura da fonte ou a composição da base MUST reprovar a base com PROTOCOLO_ILEGIVEL,
nomeando a sondagem e a consulta, quando a consulta:
- tem `texto` e `expressao` juntos, ou nenhum dos dois sem `sementes = true`;
- aponta expressão sem bloco na base, ou consulta, faceta ou parte inexistente;
- omite `consulta` numa expressão de várias consultas;
- declara `sem_proximidade` ou `distancia` numa base sem proximidade, ou as duas juntas;
- declara `distancia` igual à da base, ou que não é inteiro positivo;
- declara `restricao` com lista vazia.

#### Scenario: Expressão inexistente
- **WHEN** a SD5 da WoS declara `expressao = "EB9"`
- **THEN** a leitura da WoS reprova, nomeando SD5, a consulta 1 e EB9

#### Scenario: Sem proximidade na base que não a usa
- **WHEN** uma consulta da BRAPCI declara `sem_proximidade = true`, e a BRAPCI não declara
  proximidade
- **THEN** a leitura da BRAPCI reprova, nomeando a sondagem e a transformação

#### Scenario: Distância que não muda a consulta
- **WHEN** uma consulta da WoS declara `distancia = 5`, e a base declara `NEAR/5`
- **THEN** a leitura da WoS reprova, nomeando a sondagem, a consulta e a transformação, porque
  o controle seria cópia do teste

#### Scenario: Proximidade e distância juntas
- **WHEN** uma consulta declara `sem_proximidade = true` e `distancia = 15`
- **THEN** a leitura reprova, nomeando a sondagem, a consulta e as duas transformações

#### Scenario: Restrição vazia
- **WHEN** uma consulta da Scopus declara `restricao = { termos = [] }`
- **THEN** a leitura da Scopus reprova, nomeando a sondagem, a consulta e `restricao`

## ADDED Requirements

### Requirement: Grupo das sementes esperadas na base
Uma consulta de sondagem SHALL poder declarar `sementes = true`. O grupo das sementes é a
disjunção, por `OR`, da restrição a cada DOI das sementes que o arquivo de sementes espera na
base e que têm DOI, montada com o modelo `[composicao] doi` da fonte. O grupo acompanha o
arquivo de sementes: semente acrescentada ou retirada muda o grupo na geração seguinte, sem
edição da fonte.

#### Scenario: Semente esperada sem DOI
- **WHEN** o arquivo de sementes espera na base uma semente sem DOI
- **THEN** ela não entra no grupo

#### Scenario: Sementes alteradas depois da declaração
- **WHEN** o arquivo de sementes passa a esperar na Scopus uma semente nova com DOI, e o
  procedimento é regenerado
- **THEN** o grupo das consultas com `sementes = true` traz o DOI novo, sem edição da fonte

### Requirement: Expressão restrita às sementes
Com `expressao`, o grupo das sementes SHALL entrar unido por `AND` ao texto da consulta,
depois das demais transformações e antes das cláusulas de filtro, e SHALL combinar-se com
`sem_proximidade`, `distancia`, `metade` e `restricao`.

#### Scenario: Expressão com distância e sementes
- **WHEN** uma consulta da Scopus declara `expressao = "EB4"`, `distancia = 3` e
  `sementes = true`, a fonte declara `doi = "DOI({doi})"`, e o arquivo de sementes espera na
  Scopus SE2 e SE9, ambas com DOI
- **THEN** o texto é o de EB4 com `W/3` entre as âncoras e com
  `AND (DOI(<doi de SE2>) OR DOI(<doi de SE9>))` antes das cláusulas de filtro

### Requirement: Controle só com as sementes
Sem `texto` nem `expressao`, a consulta com `sementes = true` SHALL ser o grupo das sementes
sozinho, com as cláusulas de filtro da base e sem termo do protocolo: o controle que dá
quantas sementes a base devolve pelo DOI.

#### Scenario: Controle da WoS
- **WHEN** uma consulta da WoS declara só `papel`, `onde` e `sementes = true`, e a fonte
  declara `doi = "DO=({doi})"`
- **THEN** o texto é o grupo `DO=(…) OR DO=(…)` das sementes esperadas na WoS com DOI, com as
  cláusulas de filtro da base

### Requirement: Sementes nomeadas no roteiro
No roteiro, a origem da consulta com `sementes = true` SHALL nomear a restrição às sementes e
listar os identificadores das sementes do grupo; as esperadas na base sem DOI SHALL vir
listadas como fora do grupo.

#### Scenario: Origem com as sementes
- **WHEN** a consulta de EB4 com `distancia = 3` e `sementes = true` da Scopus inclui SE2 e
  SE9, e a Scopus espera também SE5, sem DOI
- **THEN** a origem nomeia a distância, a restrição às sementes, SE2 e SE9, e lista SE5 como
  fora do grupo

### Requirement: Restrição às sementes sem lastro reprova
A leitura da fonte ou a composição da base MUST reprovar a base com PROTOCOLO_ILEGIVEL,
nomeando a sondagem, a consulta e `sementes`, quando a consulta declara `sementes = true`
numa base sem `[composicao] doi`, ou quando nenhuma semente esperada na base tem DOI. Com
teto declarado, a consulta resolvida com o grupo que passa do teto MUST reprovar como as
demais consultas resolvidas.

#### Scenario: Base sem modelo de DOI
- **WHEN** uma consulta da BRAPCI declara `sementes = true`, e a fonte da BRAPCI não declara
  `[composicao] doi`
- **THEN** a leitura da BRAPCI reprova, nomeando a sondagem, a consulta, `sementes` e o campo
  `doi` que falta

#### Scenario: Nenhuma semente com DOI
- **WHEN** todas as sementes esperadas na base estão sem DOI
- **THEN** a base reprova, nomeando a sondagem e a consulta, porque o grupo seria vazio

### Requirement: Forma da consulta com sementes reprova
A leitura da fonte MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando a sondagem, a
consulta e os campos, quando `sementes` tem valor que não é `true`, quando `sementes = true`
vem com `texto`, ou quando uma transformação (`sem_proximidade`, `distancia`, `metade`,
`restricao`) vem sem `expressao`.

#### Scenario: Sementes com texto literal
- **WHEN** uma consulta declara `texto` e `sementes = true`
- **THEN** a leitura reprova, nomeando a sondagem, a consulta, `texto` e `sementes`

#### Scenario: Transformação sem expressão
- **WHEN** uma consulta declara `sementes = true` e `distancia = 3`, sem `expressao`
- **THEN** a leitura reprova, nomeando a sondagem, a consulta e `distancia`

### Requirement: Autoteste prova a restrição às sementes
O autoteste SHALL provar, numa cópia, a composição e cada recusa da restrição às sementes, e
cada caso MUST falhar com a composição ou a recusa correspondente desligada.

#### Scenario: Casos cobertos
- **WHEN** se executa `projeto autoteste`
- **THEN** há caso para o grupo com expressão e transformação, o controle só com as sementes,
  a semente sem DOI fora do grupo, o grupo que acompanha o arquivo de sementes alterado, o
  texto resolvido no registro, e cada recusa dos requisitos "Restrição às sementes sem lastro reprova" e "Forma da
  consulta com sementes reprova"

#### Scenario: Exclusão da semente sem DOI desligada
- **WHEN** a semente sem DOI deixa de ser excluída do grupo
- **THEN** o caso da semente sem DOI falha

#### Scenario: Recusa da base sem modelo desligada
- **WHEN** a recusa de `sementes = true` sem `[composicao] doi` é desligada
- **THEN** o caso da BRAPCI sem modelo falha
