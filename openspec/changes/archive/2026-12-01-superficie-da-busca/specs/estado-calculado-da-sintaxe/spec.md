# Spec Delta

## MODIFIED Requirements

### Requirement: Adaptador aplica só capacidade com lastro
O adaptador SHALL aplicar só a capacidade de estado `medido` ou `documentado`. A estratégia
que usa capacidade de outro estado MUST reprovar a base com PROTOCOLO_ILEGIVEL na geração e
na conferência, nomeando a capacidade, o campo da estratégia que a usa e a sondagem que a
sustentaria. O uso de cada campo da estratégia por capacidade é forma, declarada na
gramática.

#### Scenario: Aspas sem lastro
- **WHEN** a estratégia da BRAPCI põe todo termo entre aspas e `frase` da BRAPCI está
  `nao_verificado`
- **THEN** `busca gerar brapci` reprova, nomeando `frase`, o campo da composição e a
  sondagem do elemento, e não grava

#### Scenario: Capacidade documentada aplicada
- **WHEN** a estratégia da WoS usa o campo `TS=` e `campo` da WoS está `documentado`
- **THEN** a geração aplica o campo, e o procedimento da WoS sai igual ao anterior à
  mudança

#### Scenario: Capacidade não usada
- **WHEN** `vocabulario_controlado` da WoS está `nao_verificado` e a estratégia não usa
  descritor
- **THEN** essa dimensão não reprova
