# Spec Delta

## ADDED Requirements

### Requirement: Tabela de parâmetros de qualidade no contrato
A gramática SHALL declarar a tabela "Parâmetros de qualidade da busca": o título, as colunas
`Parâmetro`, `Valor` e `Uso`, as chaves admitidas (`limiar_aderencia`, `sensibilidade`,
`divergencia_fidelidade`, `fracao_cega`) e a forma do valor de cada uma (percentual; para a
faixa, dois percentuais). `documentos gramatica` SHALL exibi-la no grupo do protocolo, como
opcional.

#### Scenario: Tabela no contrato
- **WHEN** se executa `rsl documentos gramatica`
- **THEN** o grupo do protocolo traz a tabela, as quatro chaves e a forma do valor de cada
  uma, marcada como opcional

### Requirement: Trechos que remetem à tabela no contrato
A gramática SHALL declarar os trechos do protocolo que remetem à tabela "Parâmetros de
qualidade da busca" sem percentual: a regra de ajuste do conjunto-semente, a coluna "Uso dos
resultados" da EB4 e da EB5 e a nota operacional da EB4.

#### Scenario: Trechos no contrato
- **WHEN** se executa `rsl documentos gramatica`
- **THEN** o grupo do protocolo lista os quatro trechos e diz que neles percentual reprova
