## ADDED Requirements

### Requirement: Volume da filtragem do protocolo
O relatório SHALL trazer, na seção da união, o indicador `volume_filtragem`: os registros
únicos da executada na união, após a primeira passagem de deduplicação, contra a capacidade
de filtragem (`capacidade_filtragem`), na forma dos demais indicadores. A capacidade SHALL
sair com a origem, `protocolo` ou `padrão (config.toml)`. Execução defasada SHALL marcar o
indicador `defasado`.

#### Scenario: Capacidade pelo padrão
- **WHEN** o protocolo não traz `capacidade_filtragem` e o `config.toml` traz 2000
- **THEN** o indicador compara com 2000, com a origem `padrão (config.toml)`

#### Scenario: Parâmetro desconhecido na tabela de qualidade
- **WHEN** a tabela "Parâmetros de qualidade da busca" traz `parametro_inexistente`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL como parâmetro desconhecido, e a lista
  dos admitidos nomeia `capacidade_filtragem`

## REMOVED Requirements

### Requirement: Volume da filtragem
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Volume da filtragem do protocolo», com o texto vigente e as recusas como casos da recusa genérica.
