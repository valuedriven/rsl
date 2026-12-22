## MODIFIED Requirements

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
