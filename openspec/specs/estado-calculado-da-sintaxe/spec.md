# estado-calculado-da-sintaxe Specification

## Purpose

Calcular, a partir dos resultados registrados das sondagens e das fontes documentais, a
situação de cada elemento de sintaxe e regra de montagem e o estado de cada capacidade do
adaptador, de modo que nenhuma afirmação de medição exista sem o resultado que a sustenta.

## Requirements

### Requirement: Elemento verificado por sondagem tem situação calculada
O elemento de `[[sintaxe]]` ou a regra de `[[regras_de_montagem]]` que declara `sondagem`
SHALL ter situação calculada: sem resultado registrado da sondagem, `nao_verificado`; com
resultado, o `estado` da leitura observada. A citação SHALL ser calculada como `BDn/<id>` do
resultado. Esse elemento MUST NOT declarar `situacao` nem `citacao`; declarar reprova a base
com PROTOCOLO_ILEGIVEL.

#### Scenario: Sondagem sem resultado
- **WHEN** o elemento "Distância padrão de `NEAR`" da WoS declara uma sondagem que não tem
  resultado no `sondagens.toml` da WoS
- **THEN** a situação do elemento é `nao_verificado`, sem citação

#### Scenario: Sondagem com resultado
- **WHEN** uma sondagem da WoS tem resultado registrado com a leitura 1, de estado
  `medicao`
- **THEN** os elementos dessa sondagem têm situação `medicao` e a citação calculada do resultado, sem
  edição do `adaptador.toml`

#### Scenario: Leitura de estado inconclusivo
- **WHEN** o resultado de uma sondagem da ERIC registra uma leitura de estado `nao_verificado`
- **THEN** os elementos dessa sondagem têm situação `nao_verificado`, com a citação do resultado

#### Scenario: Situação transcrita
- **WHEN** um elemento da Scopus declara uma `sondagem` e `situacao = "medicao"`
- **THEN** a leitura da Scopus reprova com PROTOCOLO_ILEGIVEL, nomeando o elemento e dizendo
  que a situação é calculada do resultado

### Requirement: Elemento sem sondagem tem situação declarada
O elemento ou a regra sem `sondagem` SHALL declarar `situacao` em `oficial`, `secundaria`,
`inexistente` ou `nao_verificado`, com a `fonte` nas três primeiras e `sem_sondagem` na
última. A situação `medicao` declarada MUST reprovar a base com PROTOCOLO_ILEGIVEL: medição só
existe por resultado registrado.

#### Scenario: Fonte oficial
- **WHEN** o elemento "`TS=` — tópico" da WoS declara `situacao = "oficial"` e a `fonte`
- **THEN** a leitura aceita o elemento, com a situação declarada

#### Scenario: Medição declarada sem sondagem
- **WHEN** um elemento da BRAPCI declara `situacao = "medicao"` sem `sondagem`
- **THEN** a leitura da BRAPCI reprova, nomeando o elemento

### Requirement: Estado da capacidade calculado do elemento
Cada capacidade de `[adaptador]` SHALL apontar o elemento que a sustenta, e o seu estado
SHALL ser calculado da situação desse elemento: `medicao` dá `medido`; `oficial` ou
`secundaria`, `documentado`; `nao_verificado`, `nao_verificado`; `inexistente`,
`inexistente`. A capacidade MUST NOT declarar `estado`; declarar reprova a base.

#### Scenario: Capacidade medida
- **WHEN** `[adaptador.numero]` da WoS aponta "Lematização", e o elemento tem situação
  calculada `medicao`
- **THEN** o estado de `numero` da WoS é `medido`

#### Scenario: Capacidade documentada
- **WHEN** `[adaptador.campo]` da Scopus aponta um elemento de situação `oficial`
- **THEN** o estado de `campo` da Scopus é `documentado`

#### Scenario: Capacidade sem lastro
- **WHEN** `[adaptador.frase]` da BRAPCI aponta um elemento cuja sondagem não tem resultado
- **THEN** o estado de `frase` da BRAPCI é `nao_verificado`

#### Scenario: Estado transcrito
- **WHEN** `[adaptador.frase]` declara `estado = "medido"`
- **THEN** a leitura reprova a base, nomeando a capacidade e dizendo que o estado é
  calculado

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
`buscas sondar --base <base> --sondagem SNDn`, ou pela folha de sessão (`--folha`).

#### Scenario: Capacidades na §1
- **WHEN** se gera o procedimento da WoS
- **THEN** a §1 traz a tabela das capacidades com `campo: documentado`, `numero: medido`
  e o elemento de cada uma

#### Scenario: Sondagem que bloqueia a base
- **WHEN** a sondagem da BRAPCI que sustenta `frase` não tem resultado
- **THEN** `buscas gerar --base brapci` reprova, nomeando a sondagem, e `buscas sondar --base brapci --sondagem SNDn` imprime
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
