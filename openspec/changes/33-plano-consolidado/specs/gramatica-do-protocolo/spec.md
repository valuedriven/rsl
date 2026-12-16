## ADDED Requirements

### Requirement: Marcadores do modelo do plano no contrato
`projeto mostrar --gramatica` SHALL trazer o grupo do modelo de `[gestao] modelo_plano`, com
um marcador por chave de `[gestao.plano]`, derivado do esquema da configuração.

#### Scenario: Grupo do modelo do plano
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** a saída traz o grupo do modelo do plano, com os marcadores `introducao`, `escopo`,
  `cronograma`, `recursos`, `custos`, `qualidade`, `riscos` e `uso_ia`
