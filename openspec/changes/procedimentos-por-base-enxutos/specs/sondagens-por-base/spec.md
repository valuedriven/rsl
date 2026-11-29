# Spec Delta

## MODIFIED Requirements

### Requirement: Roteiro escrito no procedimento
O procedimento gerado SHALL trazer, na seção 1, a coluna "Sondagem" na tabela de sintaxe,
com o `SDn` ou o motivo de `sem_sondagem`. Quando houver sondagem sem resultado registrado
vigente, SHALL trazer também a subseção `### Sondagens a executar`, só com essas sondagens. A subseção SHALL abrir com a linha fixa de segurança:
uma consulta por vez, sem nova tentativa automática, parada diante de captcha, aviso de
atividade atípica ou bloqueio. As sondagens SHALL vir na ordem de `depende_de` e, dentro
dela, na ordem do `id`. Dependência de sondagem registrada SHALL aparecer como
"SDn (registrada)".

#### Scenario: Ordem por dependência
- **WHEN** a SD1 depende da SD4
- **THEN** a SD4 aparece antes da SD1 no roteiro

#### Scenario: Sondagem registrada fora do roteiro
- **WHEN** a ERIC tem 21 sondagens e 20 delas têm resultado registrado vigente
- **THEN** `### Sondagens a executar` traz só a sondagem sem resultado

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
`sondagens registrar`.

#### Scenario: Sondagem de proximidade
- **WHEN** a fonte da WoS declara a SD1, com o teste `TS=(ontology NEAR/5 education)`, o
  controle `TS=(ontology AND education)` e três leituras
- **THEN** o procedimento da WoS traz `#### SD1 — …` com os dois blocos rotulados "teste"
  e "controle", a tabela com as três leituras e a linha "NEAR/x entre grupos" com SD1 na
  coluna "Sondagem"

#### Scenario: Consulta por referência no roteiro
- **WHEN** a SD5 da WoS declara `expressao = "EB4"`
- **THEN** a linha que precede o bloco diz que a consulta é EB4 e o seu número de
  caracteres, e o bloco contém só o texto de EB4

#### Scenario: Strings alteradas
- **WHEN** o quadro terminológico muda, as strings e o procedimento da WoS são regenerados
- **THEN** o bloco da SD5 acompanha o novo texto de EB4 sem edição da fonte, e o
  procedimento não gerado de novo reprova em `documentos conferir`

#### Scenario: Resultado registrado no roteiro
- **WHEN** a SD1 da Scopus tem `sd1-2026-11-27` e a SD3 continua sem resultado
- **THEN** o procedimento gravado traz a SD1 na tabela das sondagens registradas, com
  `(BD2/sd1-2026-11-27)`, e a SD3 no roteiro, sem resultado

#### Scenario: Sem evidência a registrar
- **WHEN** o procedimento de qualquer base é gerado
- **THEN** nenhuma sondagem traz o bloco "Evidência a registrar"

## ADDED Requirements

### Requirement: Sondagens registradas em tabela
O procedimento gerado SHALL trazer, na seção 1, a subseção `### Sondagens registradas`,
quando houver sondagem com resultado registrado vigente, com uma linha por sondagem:
sondagem, objetivo, leitura, conclusão e estado da leitura e a citação `(BDn/<id>)`. A
subseção SHALL remeter a `procedimentos gerar <sigla> --sondagem SDn` para o roteiro completo.

#### Scenario: Linha da sondagem registrada
- **WHEN** a SD1 da ERIC tem `sd1-2026-11-26` com a leitura 1
- **THEN** a tabela traz SD1, o objetivo, a leitura 1, a conclusão e o estado dessa leitura e
  `(BD3/sd1-2026-11-26)`

#### Scenario: Nenhuma registrada
- **WHEN** nenhuma sondagem da base tem resultado registrado
- **THEN** o procedimento não tem a subseção `### Sondagens registradas`

### Requirement: Roteiro de sondagem registrada sob pedido
`procedimentos gerar <sigla> --sondagem SDn` SHALL imprimir o roteiro completo da sondagem,
na forma de cada sondagem no roteiro, com o resultado vigente, e MUST NOT gravar. Sondagem
inexistente na fonte da base MUST sair com USO, nomeando a sondagem e a base.

#### Scenario: Refazer uma sondagem
- **WHEN** se executa `procedimentos gerar eric --sondagem SD8`
- **THEN** a saída traz o roteiro completo da SD8 com o resultado vigente, e nenhum arquivo
  muda

#### Scenario: Sondagem inexistente
- **WHEN** se executa `procedimentos gerar eric --sondagem SD99`
- **THEN** o comando sai com USO, nomeando SD99 e a ERIC
