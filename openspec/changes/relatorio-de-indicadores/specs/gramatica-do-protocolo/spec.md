# Spec Delta

## ADDED Requirements

### Requirement: Tabela de parâmetros de qualidade no contrato
A gramática SHALL declarar a tabela "Parâmetros de qualidade da busca": o título, as colunas
`Parâmetro`, `Valor` e `Uso`, as chaves admitidas (`limiar_aderencia`, `sensibilidade`,
`divergencia_fidelidade`) e a forma do valor de cada uma (percentual; para a faixa, dois
percentuais). `documentos gramatica` SHALL exibi-la no grupo do protocolo, como opcional.

#### Scenario: Tabela no contrato
- **WHEN** se executa `rsl documentos gramatica`
- **THEN** o grupo do protocolo traz a tabela, as três chaves e a forma do valor de cada uma,
  marcada como opcional
