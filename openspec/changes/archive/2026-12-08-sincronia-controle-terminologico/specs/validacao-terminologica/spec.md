## MODIFIED Requirements

### Requirement: Linha do termo resulta da decisão do ReT
A linha esperada de um termo no CT SHALL ser calculada sobre a tabela desse termo, na faceta
e no idioma dele: `descritores`, se `aceite_ReT = true` e `recomendacao = descritor`;
`relacionados`, se `aceite_ReT = true` e `recomendacao = sinônimo`; senão **sem
recomendação**. Com a validação completa (registro presente e todo termo do quadro com
aceite), termo em "Descritores correspondentes" sem linha esperada `descritores`, e termo
com linha esperada `descritores` fora dela, MUST reprovar em `documentos validar`. Com a
validação incompleta, essa divergência SHALL ser relatada, com o número de termos sem
aceite. Fora disso, a divergência SHALL ser relatada, e não reprovada. Termo com
`aceite_ReT = true` e sem recomendação, em "Termo livre" ou em "Termos sinônimos ou
relacionados", MUST NOT ser relatado: o aceite do ReT decide a posição.

#### Scenario: Descritor em um instrumento
- **WHEN** `ontology` (FCT1, en) tem `recomendacao = descritor` e `aceite_ReT = true`
- **THEN** a linha esperada é "Descritores correspondentes"

#### Scenario: Descritor aceito fora da linha
- **WHEN** o mesmo termo está em "Termo livre" no quadro e todo termo do quadro tem aceite
- **THEN** `documentos validar` reprova, nomeando o termo e a linha esperada

#### Scenario: Validação incompleta
- **WHEN** algum termo do quadro ainda não tem aceite, e um termo está em "Descritores
  correspondentes" sem `aceite_ReT = true` + `descritor`
- **THEN** `documentos validar` não reprova por isso; relata a divergência como validação
  incompleta, e `termos validar` a lista na fase 1 como relatada

#### Scenario: Equivalente sem descritor
- **WHEN** `contexto de aprendizaje` tem `recomendacao = sinônimo` e `aceite_ReT = true`
- **THEN** a linha esperada é "Termos sinônimos ou relacionados", e a divergência é relatada
  sem reprovar

#### Scenario: Aceito sem recomendação
- **WHEN** `modelo conceitual` (FCT1, pt) tem `aceite_ReT = true`, sem recomendação, e está
  em "Termos sinônimos ou relacionados"
- **THEN** nem `documentos validar` nem `termos validar` relatam o termo

#### Scenario: Parecer recusado
- **WHEN** `ontology` tem `recomendacao = descritor` e `aceite_ReT = false`
- **THEN** não há linha esperada, e, com a validação completa, o termo em "Descritores
  correspondentes" reprova

#### Scenario: Instrumento manual pendente
- **WHEN** `learning context` (FCT4, en) só tem instrumento `Manual` e a tabela dele não tem
  recomendação
- **THEN** não há linha esperada, e a linha fica a decidir pelo ReT

#### Scenario: Proposta da máquina sem decisão
- **WHEN** `ontology` tem `recomendacao = descritor` e `aceite_ReT` vazio
- **THEN** não há linha esperada, e a linha fica a decidir pelo ReT

#### Scenario: Planilha ausente
- **WHEN** o registro não existe
- **THEN** não há linha esperada para termo algum, a validação é incompleta, e o termo em
  "Descritores correspondentes" é relatado

## ADDED Requirements

### Requirement: Classificação relatada igualmente pelos dois comandos
`termos validar` SHALL trazer, depois dos blocos de verificação, uma seção de relato da
classificação, com as mesmas divergências que `documentos validar` relata pela regra "Linha
do termo resulta da decisão do ReT", na mesma redação, sem reprovar e sem gravar. A seção
SHALL aparecer sempre, e a vazia SHALL trazer "— sem ocorrências". A seção MUST NOT alterar o
"Nada pendente" dos blocos de verificação. Ela SHALL terminar com a orientação: editar a linha
do termo no quadro do protocolo ou registrar a decisão do ReT no registro, e depois executar
`termos validar --gravar`.

#### Scenario: Mesma divergência nos dois comandos
- **WHEN** `contexto de aprendizaje` tem `true` + `sinônimo` e está em "Termo livre"
- **THEN** `termos validar` e `documentos validar` relatam a mesma linha, e nenhum dos dois
  reprova por ela

#### Scenario: Seção vazia
- **WHEN** não há divergência de classificação
- **THEN** a seção de `termos validar` traz "— sem ocorrências"

### Requirement: Autoteste prova o relato comum da classificação
O autoteste SHALL provar que o termo aceito sem recomendação não é relatado, que o termo sem
aceite continua relatado, e que os dois comandos relatam o mesmo conjunto de divergências
para o mesmo quadro e registro, falhando se um deles divergir.

#### Scenario: Comandos divergentes
- **WHEN** o autoteste troca a regra de um dos dois comandos para relatar o aceito sem
  recomendação
- **THEN** o autoteste falha
