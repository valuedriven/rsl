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
- **THEN** `buscas gerar --base brapci` reprova, nomeando `frase`, o campo da composição e a
  sondagem do elemento, e não grava

#### Scenario: Capacidade documentada aplicada
- **WHEN** a estratégia da WoS usa o campo `TS=` e `campo` da WoS está `documentado`
- **THEN** a geração aplica o campo, e o procedimento da WoS sai igual ao anterior à
  mudança

#### Scenario: Capacidade não usada
- **WHEN** `vocabulario_controlado` da WoS está `nao_verificado` e a estratégia não usa
  descritor
- **THEN** essa dimensão não reprova

### Requirement: Estado exibido no procedimento
A §1 do procedimento SHALL mostrar, por elemento, a situação e a citação calculadas e, por
capacidade, o estado calculado e o elemento que o sustenta. A §7 SHALL listar as sondagens
sem resultado que não bloqueiam a base. A sondagem que sustenta capacidade usada sem lastro
não integra procedimento gerado: a base reprova na geração, e o roteiro dela sai por
`buscas sondar --base <base> --sondagem SDn`, ou pela folha de sessão (`--folha`).

#### Scenario: Capacidades na §1
- **WHEN** se gera o procedimento da WoS
- **THEN** a §1 traz a tabela das capacidades com `campo: documentado`, `numero: medido`
  e o elemento de cada uma

#### Scenario: Sondagem que bloqueia a base
- **WHEN** a SD2 da BRAPCI sustenta `frase` e não tem resultado
- **THEN** `buscas gerar --base brapci` reprova, nomeando a SD2, e `buscas sondar --base brapci --sondagem SD2` imprime
  o roteiro completo, sem gerar procedimento

### Requirement: Autoteste prova o estado calculado
O autoteste SHALL provar, numa cópia, cada cálculo e cada reprovação desta capacidade, e cada
caso MUST falhar com o cálculo ou a reprovação correspondente desligada.

#### Scenario: Casos cobertos
- **WHEN** se executa `projeto validar --autoteste`
- **THEN** há caso para sondagem sem resultado, com resultado, com leitura inconclusiva,
  situação transcrita, medição declarada sem sondagem, cada mapeamento de estado da
  capacidade, estado transcrito, estratégia que usa capacidade sem lastro e capacidade
  documentada aplicada

#### Scenario: Bloqueio desligado
- **WHEN** a reprovação da estratégia que usa capacidade sem lastro é desligada
- **THEN** o caso das aspas sem lastro falha
