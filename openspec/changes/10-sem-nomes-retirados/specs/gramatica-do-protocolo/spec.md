## ADDED Requirements

### Requirement: Tabela de parâmetros de qualidade no contrato da gramática
A gramática SHALL declarar a tabela "Parâmetros de qualidade da busca": o título, as colunas
`Parâmetro`, `Valor` e `Uso`, as chaves admitidas (`limiar_recuperacao_sementes`, `sensibilidade`,
`divergencia_fidelidade`, `fracao_cega`, `capacidade_filtragem`) e a forma do valor de cada uma
(percentual; para a faixa, dois percentuais; para `capacidade_filtragem`, inteiro positivo de
registros). `projeto mostrar --gramatica` SHALL exibi-la no grupo do protocolo, como opcional.

#### Scenario: Tabela no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** o grupo do protocolo traz a tabela, as cinco chaves e a forma do valor de cada
  uma, marcada como opcional

#### Scenario: Parâmetro desconhecido na tabela do protocolo
- **WHEN** a tabela do protocolo traz a linha `parametro_inexistente`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL como parâmetro desconhecido, e a lista
  dos admitidos nomeia `limiar_recuperacao_sementes`

## REMOVED Requirements

### Requirement: Tabela de parâmetros de qualidade no contrato
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Tabela de parâmetros de qualidade no contrato da gramática», com o texto vigente e as recusas como casos da recusa genérica.
