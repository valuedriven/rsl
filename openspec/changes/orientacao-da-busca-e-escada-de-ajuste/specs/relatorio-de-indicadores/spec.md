## ADDED Requirements

### Requirement: Volume da triagem
O relatório SHALL trazer, na seção da união, o indicador `volume_triagem`: os registros
únicos da executada na união, após a primeira passagem de deduplicação, contra a capacidade
de triagem do protocolo, na forma dos demais indicadores. A leitura da regra SHALL repetir a
regra de decisão da escada para a combinação do volume com a recuperação das sementes da
união: volume acima da capacidade indica a escada de precisão; recuperação abaixo do limiar
com volume dentro da capacidade indica a escada de revocação; os dois reprovados indicam
conflito a decidir pelo pesquisador. Sem capacidade declarada, o indicador SHALL sair
`não medido`, com o motivo "capacidade de triagem não declarada". Execução defasada SHALL
marcar o indicador `defasado`.

#### Scenario: Volume dentro da capacidade com recuperação reprovada
- **WHEN** a união tem 400 registros únicos, a capacidade é 3000 e a recuperação das
  sementes da união está abaixo do limiar
- **THEN** o indicador traz 400 sobre 3000, e a leitura diz que a regra indica a escada de
  revocação

#### Scenario: Conflito
- **WHEN** o volume excede a capacidade e a recuperação das sementes da união está abaixo
  do limiar
- **THEN** a leitura diz que a regra indica conflito a decidir pelo pesquisador, e nenhum
  arquivo além do relatório é gravado

#### Scenario: Capacidade não declarada
- **WHEN** o protocolo não traz `capacidade_triagem`
- **THEN** o indicador sai `não medido`, com o motivo, e entra na lista do que não foi medido
