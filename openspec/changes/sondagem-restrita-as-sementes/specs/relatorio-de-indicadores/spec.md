## RENAMED Requirements

- FROM: `### Requirement: Aderência ao conjunto-semente`
- TO: `### Requirement: Recuperação das sementes`

## MODIFIED Requirements

### Requirement: Forma de cada indicador
Cada indicador SHALL trazer a base ou a união, o conjunto medido, as execuções lidas com a
data, o numerador, o denominador, o valor, o limiar com a origem (`protocolo` ou `padrão
(config.toml)`) e a leitura da regra. Indicador sem dado SHALL sair como `não medido`, com o
motivo, e MUST NOT sair como zero nem como aprovado.

#### Scenario: Linha completa
- **WHEN** a recuperação das sementes da WoS foi medida
- **THEN** a linha traz o conjunto (sementes indexadas na WoS), a execução lida e a data, o
  numerador, o denominador, a proporção e o limiar com a origem

#### Scenario: Fidelidade sem piloto
- **WHEN** a ERIC não tem execução direta de EB2 nem de EB3
- **THEN** a fidelidade da ERIC sai `não medido`, com o motivo "sem piloto de fidelidade"

### Requirement: Execução defasada sinalizada
Indicador calculado sobre execução cujo texto registrado difere do texto vigente da expressão
na base SHALL sair marcado `defasado`, nomeando a execução, e MUST NOT ser comparado ao
limiar. Em expressão particionada, o texto vigente é o de qualquer uma das suas consultas na
fonte da base; execução sem texto registrado também é defasada.

#### Scenario: Strings mudaram depois da execução
- **WHEN** o quadro terminológico mudou depois da execução da EB4 na Scopus
- **THEN** todo indicador da Scopus que lê essa execução — recuperação das sementes, calibração,
  sensibilidade, fração elegível da diferença e fidelidade — sai `defasado`, sem leitura da
  regra

#### Scenario: Expressão particionada
- **WHEN** a EB4 da ERIC é executada em quatro consultas e uma das execuções registradas tem
  texto que não é o de nenhuma consulta vigente da EB4
- **THEN** os indicadores da ERIC que leem essa execução saem `defasado`, nomeando-a

#### Scenario: Partição vigente
- **WHEN** cada execução registrada da EB4 da ERIC tem o texto de uma das consultas vigentes
- **THEN** nenhuma é marcada `defasado`

### Requirement: Recuperação das sementes
A recuperação das sementes SHALL ser, por base, as sementes recuperadas pela executada sobre as sementes com
a base em `bases` (sementes indexadas na base, e não o conjunto inteiro), e, na união, as sementes recuperadas em ao menos uma base sobre as
sementes com ao menos uma base, pela regra de recuperação de `derivacao-das-expressoes`, com
o limiar de recuperação das sementes. Semente fora de toda base MUST NOT entrar em denominador.

#### Scenario: União abaixo do limiar
- **WHEN** a recuperação das sementes da união é 0,74 e o limiar é 0,80
- **THEN** a leitura da regra diz que a regra de ajuste do protocolo pede revisão da
  estratégia antes da busca definitiva
