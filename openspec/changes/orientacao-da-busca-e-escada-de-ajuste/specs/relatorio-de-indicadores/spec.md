## ADDED Requirements

### Requirement: Volume da triagem
O relatório SHALL trazer, na seção da união, o indicador `volume_triagem`: os registros
únicos da executada na união, após a primeira passagem de deduplicação, contra a capacidade
de triagem do protocolo, na forma dos demais indicadores. A leitura da regra SHALL repetir a
regra de decisão da escada para a combinação do volume com a recuperação das sementes da
união: volume acima da capacidade indica a escada de precisão; recuperação abaixo do limiar
com volume dentro da capacidade indica a escada de revocação; os dois reprovados indicam
conflito a decidir pelo pesquisador. A capacidade SHALL sair com a origem, `protocolo` ou
`padrão (config.toml)`. Execução defasada SHALL marcar o indicador `defasado`.

#### Scenario: Volume dentro da capacidade com recuperação reprovada
- **WHEN** a união tem 400 registros únicos, a capacidade é 2000 e a recuperação das
  sementes da união está abaixo do limiar
- **THEN** o indicador traz 400 sobre 2000, e a leitura diz que a regra indica a escada de
  revocação

#### Scenario: Conflito
- **WHEN** o volume excede a capacidade e a recuperação das sementes da união está abaixo
  do limiar
- **THEN** a leitura diz que a regra indica conflito a decidir pelo pesquisador, e nenhum
  arquivo além do relatório é gravado

#### Scenario: Capacidade pelo padrão
- **WHEN** o protocolo não traz `capacidade_triagem` e o `config.toml` traz 2000
- **THEN** o indicador compara com 2000, com a origem `padrão (config.toml)`
