## MODIFIED Requirements

### Requirement: Tabela de parâmetros de qualidade no contrato
A gramática SHALL declarar a tabela "Parâmetros de qualidade da busca": o título, as colunas
`Parâmetro`, `Valor` e `Uso`, as chaves admitidas (`limiar_recuperacao_sementes`, `sensibilidade`,
`divergencia_fidelidade`, `fracao_cega`) e a forma do valor de cada uma (percentual; para a
faixa, dois percentuais). `documentos gramatica` SHALL exibi-la no grupo do protocolo, como
opcional.

#### Scenario: Tabela no contrato
- **WHEN** se executa `rsl documentos gramatica`
- **THEN** o grupo do protocolo traz a tabela, as quatro chaves e a forma do valor de cada
  uma, marcada como opcional

#### Scenario: Chave antiga do limiar
- **WHEN** a tabela do protocolo traz a linha `limiar_aderencia`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL como parâmetro desconhecido, e a lista
  dos admitidos nomeia `limiar_recuperacao_sementes`
