## MODIFIED Requirements

### Requirement: Consulta por referência a uma expressão
Uma consulta de sondagem SHALL poder declarar `expressao`, com o identificador de uma expressão do protocolo, no lugar de `texto`. O
texto da consulta é então o da expressão na composição corrente da base, o mesmo da seção 4.
Quando a expressão tem mais de uma consulta, `consulta` SHALL dizer qual: o identificador
dela ou `mais_longa`. Com uma só, `consulta` é dispensável.

#### Scenario: Expressão de consulta única
- **WHEN** a SD5 da WoS declara `expressao` com a geral, e a geral tem uma só consulta
- **THEN** o roteiro traz, no bloco da consulta, o mesmo texto do bloco da geral da seção 4

#### Scenario: Expressão particionada
- **WHEN** a SD12 da ERIC declara `expressao` com a geral e `consulta = "mais_longa"`, e a geral tem
  várias consultas
- **THEN** o roteiro traz o texto da consulta da geral com mais caracteres e o identificador
  dela

### Requirement: Transformações declaradas da referência
Uma consulta por referência SHALL poder declarar uma transformação de conjunto fechado,
aplicada na composição da expressão, e não no texto final:
- `sem_proximidade = true` une as âncoras por `AND` no lugar do operador de proximidade;
- `distancia = N`, com N inteiro positivo, mantém o operador de proximidade da base com a
  distância N no lugar da declarada;
- `metade = { faceta = "FCTn", parte = 1 | 2 }` mantém só uma das duas metades contíguas dos
  termos da faceta. A primeira metade fica com o termo excedente;
- `restricao = { termos = [...] }` acrescenta, unido por `AND` e antes das cláusulas de
  filtro, um grupo com os termos em forma literal, no campo das âncoras e com a regra de
  aspas da base.

As transformações se combinam, exceto `sem_proximidade` com `distancia`. No roteiro, a
origem da consulta SHALL nomear cada transformação, e os termos de `restricao` SHALL vir
listados com a marca "fora do protocolo".

#### Scenario: Controle sem proximidade
- **WHEN** a SD2 da Scopus declara, no controle, `expressao` com a geral e
  `sem_proximidade = true`
- **THEN** o controle é o texto da geral com `AND` entre os grupos das âncoras, e o teste
  com `expressao` com a geral é o texto dela com `W/5`; os dois diferem só nesse operador

#### Scenario: Metades de uma faceta
- **WHEN** a SD4 da BRAPCI declara dois controles com `expressao` com a geral e `metade` da
  faceta 🟦, partes 1 e 2
- **THEN** cada controle traz a geral com metade dos termos da faceta 🟦, e a união dos termos
  das duas metades, na ordem, é a string inteira da faceta

#### Scenario: Outra distância de proximidade
- **WHEN** uma consulta da WoS declara `expressao` com a geral e `distancia = 15`, e a base
  declara `NEAR` com distância 5
- **THEN** o texto é o da geral com `NEAR/15` entre os grupos das âncoras, e difere do texto
  da geral só nesse operador

#### Scenario: Grupo de restrição
- **WHEN** uma consulta da WoS declara `expressao` com a geral, `sem_proximidade = true` e
  `restricao = { termos = ["machine learning", "deep learning"] }`
- **THEN** o texto é o da geral com `AND` entre as âncoras e com
  `AND TS=("machine learning" OR "deep learning")` antes das cláusulas de filtro, e o roteiro
  lista os dois termos como fora do protocolo

#### Scenario: Strings alteradas depois da declaração
- **WHEN** o quadro terminológico da FCT2 muda, e o procedimento da WoS é regenerado
- **THEN** as consultas com `distancia` e com `restricao` trazem a STR2 nova, sem edição da
  fonte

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
- **WHEN** a SD5 da WoS declara `expressao` com um identificador que o protocolo não declara
- **THEN** a leitura da WoS reprova, nomeando SD5, a consulta 1 e o identificador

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

### Requirement: Consulta literal sem marca de referência
O `texto` de uma consulta de sondagem MUST NOT conter marca de referência a outro trecho do
procedimento: identificador de expressão, de string ou de faceta (`STRn`, `FCTn`), a cor de
uma faceta ou "procedimento gerado". Isso reprova a base com PROTOCOLO_ILEGIVEL, nomeando a
sondagem, a consulta e a marca, e indicando o uso de `expressao`.

#### Scenario: Consulta em prosa
- **WHEN** a SD4 da Scopus declara em `texto` o identificador da geral seguido de "no procedimento gerado"
- **THEN** a leitura da Scopus reprova, nomeando SD4, a consulta 1 e a marca (o identificador), e
  indica `expressao`

#### Scenario: Consulta literal comum
- **WHEN** a SD1 da WoS declara `texto = "TS=(ontology AND education)"`
- **THEN** essa consulta não reprova

### Requirement: Forma de cada sondagem no roteiro
Cada sondagem SHALL vir em `#### SDn — <objetivo>`, nesta ordem:
1. os elementos verificados, com a situação atual;
2. os pré-requisitos;
3. cada consulta em bloco cercado que contém só a consulta, pronta para colar, precedida do
   papel e do lugar de submissão; na consulta por referência, também da origem (expressão,
   consulta e transformação) e do número de caracteres;
4. os passos numerados;
5. o que observar;
6. a tabela de leitura, com resultado, conclusão e estado;
7. o resultado registrado vigente, com a citação `(BDn/<id>)`, a data e a leitura, só no
   roteiro impresso de uma sondagem registrada.

O roteiro MUST NOT pedir evidência a guardar em arquivo: o que se registra é o resultado, por
`buscas sondar`.

#### Scenario: Sondagem de proximidade
- **WHEN** a fonte da WoS declara a SD1, com o teste `TS=(ontology NEAR/5 education)`, o
  controle `TS=(ontology AND education)` e três leituras
- **THEN** o procedimento da WoS traz `#### SD1 — …` com os dois blocos rotulados "teste"
  e "controle", a tabela com as três leituras e a linha "NEAR/x entre grupos" com SD1 na
  coluna "Sondagem"

#### Scenario: Consulta por referência no roteiro
- **WHEN** a SD5 da WoS declara `expressao` com a geral
- **THEN** a linha que precede o bloco diz que a consulta é a geral e o seu número de
  caracteres, e o bloco contém só o texto da geral

#### Scenario: Strings alteradas
- **WHEN** o quadro terminológico muda, as strings e o procedimento da WoS são regenerados
- **THEN** o bloco da SD5 acompanha o novo texto da geral sem edição da fonte, e o
  procedimento não gerado de novo reprova em `buscas validar`

#### Scenario: Resultado registrado no roteiro
- **WHEN** a SD1 da Scopus tem `sd1-2026-11-27` e a SD3 continua sem resultado
- **THEN** o procedimento gravado traz a SD1 na tabela das sondagens registradas, com
  `(BD2/sd1-2026-11-27)`, e a SD3 no roteiro, sem resultado

#### Scenario: Sem evidência a registrar
- **WHEN** o procedimento de qualquer base é gerado
- **THEN** nenhuma sondagem traz o bloco "Evidência a registrar"

### Requirement: Forma do resultado registrado
O resultado gravado SHALL ter `id` (`sd<n>-<data>`), `sondagem`, `data_hora`, `consultas`
(texto submetido, retorno e, quando houver, mensagem da interface de cada uma), `leitura` (o
número da leitura observada), `leitura_origem` (`calculada` ou `declarada`), `observacao` e
`selo`, e, quando houver exportação,
`exportacao`. `leitura_origem` é opcional no resultado gravado; o registro novo MUST gravá-lo. O resultado e o estado da leitura SHALL ser lidos do roteiro no momento do
cálculo, e não copiados para o resultado. O texto submetido de uma consulta por referência
SHALL ser o literal resolvido no momento do registro, salvo `--submetido`. Ao terminar, o
comando SHALL exibir a citação `BDn/<id>` e, por elemento da sondagem e por capacidade que
ele sustenta, a situação e o estado calculados. O comando MUST NOT alterar o roteiro, o
`adaptador.toml` nem o `estrategia.toml`.

#### Scenario: Sondagem já feita registrada depois
- **WHEN** se executa `buscas sondar --base eric --sondagem SD3 --retorno 1 0 --retorno 2 214 --leitura 2 --data-hora 2026-11-12T15:40`
- **THEN** o bloco da ERIC ganha o resultado `sd3-2026-11-12`, com as duas consultas, os
  retornos, a leitura `2` e o selo. A saída mostra `BD3/sd3-2026-11-12` e os elementos de SD3
  com a situação da leitura 2

#### Scenario: Registro de consulta por referência
- **WHEN** se registra a SD5 da WoS, cuja consulta declara `expressao` com a geral
- **THEN** o texto gravado da consulta é o literal da geral naquele momento, não a referência

#### Scenario: Leitura lida da fonte
- **WHEN** o resultado `sd3-2026-11-12` aponta a leitura 2 e a leitura 2 do roteiro da ERIC
  passa a ter outro `estado`
- **THEN** a situação calculada dos elementos acompanha o `estado` novo, sem alteração do
  resultado nem do selo

### Requirement: Expressão restrita às sementes
Com `expressao`, o grupo das sementes SHALL entrar unido por `AND` ao texto da consulta,
depois das demais transformações e antes das cláusulas de filtro, e SHALL combinar-se com
`sem_proximidade`, `distancia`, `metade` e `restricao`.

#### Scenario: Expressão com distância e sementes
- **WHEN** uma consulta da Scopus declara `expressao` com a geral, `distancia = 3` e
  `sementes = true`, a fonte declara `doi = "DOI({doi})"`, e o arquivo de sementes espera na
  Scopus SE2 e SE9, ambas com DOI
- **THEN** o texto é o da geral com `W/3` entre as âncoras e com
  `AND (DOI(<doi de SE2>) OR DOI(<doi de SE9>))` antes das cláusulas de filtro

### Requirement: Sementes nomeadas no roteiro
No roteiro, a origem da consulta com `sementes = true` SHALL nomear a restrição às sementes e
listar os identificadores das sementes do grupo; as esperadas na base sem DOI SHALL vir
listadas como fora do grupo.

#### Scenario: Origem com as sementes
- **WHEN** a consulta da geral com `distancia = 3` e `sementes = true` da Scopus inclui SE2 e
  SE9, e a Scopus espera também SE5, sem DOI
- **THEN** a origem nomeia a distância, a restrição às sementes, SE2 e SE9, e lista SE5 como
  fora do grupo
