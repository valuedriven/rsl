## ADDED Requirements

### Requirement: Lacuna de representação na amostra da diferença
O relatório SHALL exibir, por base, o indicador da lacuna de representação: entradas da
amostra da diferença com todas as âncoras `true` e todas as não âncoras `false` em `facetas`,
sobre as entradas com todas as facetas classificadas, com numerador, denominador, fração
classificada, método de amostragem e a contagem de `true` por faceta. O indicador é
descritivo e MUST NOT ter limiar nem leitura de regra.

#### Scenario: Amostra completa
- **WHEN** as 53 entradas da amostra da Scopus têm as quatro facetas classificadas, 9 com só
  as âncoras `true`
- **THEN** o indicador sai `medido`, com 9/53, a contagem por faceta e nenhuma leitura de
  regra

#### Scenario: Classificação incompleta
- **WHEN** só metade da amostra da WoS tem as facetas classificadas
- **THEN** o indicador sai `parcial`, com a fração classificada

### Requirement: Alcance e estado do indicador da lacuna
A linha do indicador SHALL declarar que a medida vale dentro da sonda e da literatura
alcançada e não mede registros fora da expressão da sonda. Amostra ausente sai `não medido`;
execução da executada ou da sonda defasada sai `defasado`, com a mesma marca dos demais
indicadores.

#### Scenario: Declaração do alcance
- **WHEN** o indicador da lacuna da WoS é exibido
- **THEN** a linha diz que a medida vale dentro da sonda e da literatura alcançada

#### Scenario: Amostra ausente
- **WHEN** a ERIC não tem arquivo de sensibilidade
- **THEN** o indicador da ERIC sai `não medido`, nomeando o arquivo
