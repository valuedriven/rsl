# Spec Delta — fonte-do-procedimento

## ADDED Requirements

### Requirement: Situação do elemento é editada na fonte
Cada elemento de `[[sintaxe]]` e cada regra de `[[regras_de_montagem]]` SHALL manter
`situacao` e, na `medicao`, `citacao`, editados na fonte. O resultado registrado MUST NOT
sobrescrever esse valor: o gerador e as conferências leem a situação da fonte, e
`dados conferir` reprova a divergência (`sondagens-por-base`), nomeando o elemento e a
mudança a aplicar.

#### Scenario: Resultado registrado sem aplicação
- **WHEN** `sd3-2026-11-12` registra a leitura de estado `medicao` e o elemento de SD3 na
  fonte da ERIC continua `nao_verificado`
- **THEN** o procedimento gerado mostra `nao_verificado`, e `dados conferir` reprova a
  ERIC, nomeando o elemento e a citação a aplicar

#### Scenario: Mudança aplicada
- **WHEN** o elemento passa a `situacao = "medicao"` e `citacao = "BD3/sd3-2026-11-12"`
- **THEN** o procedimento gerado passa a mostrar `medicao` com a citação, e essa dimensão
  não reprova

#### Scenario: Sondagem que contradiz a estratégia
- **WHEN** a leitura medida derruba uma regra de composição e o pesquisador decide mudar a
  estratégia
- **THEN** o elemento recebe a situação medida e a citação, e a mudança de composição é
  feita como emenda própria; as duas não se confundem
