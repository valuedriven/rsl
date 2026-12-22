## ADDED Requirements

### Requirement: Perda da restrição e fração elegível
A sensibilidade SHALL ser, por base, os registros da perda da restrição sobre os registros
únicos da geral, sem limiar. A fração elegível da perda SHALL ser os elegíveis sobre os
registros classificados da amostra da perda, com o método de amostragem, a fração classificada
e a faixa de sensibilidade.

#### Scenario: Amostra parcial
- **WHEN** metade da amostra da Scopus está classificada
- **THEN** a fração elegível sai `parcial`, com a fração classificada, sem leitura da regra

#### Scenario: Sensibilidade pela geral
- **WHEN** a geral da WoS tem 1.000 registros únicos e a perda da restrição tem 600
- **THEN** a sensibilidade da WoS é 600/1.000, sem leitura de regra

### Requirement: Integridade das execuções na base
O relatório SHALL trazer, por base, o retorno exibido contra os registros lidos de cada
execução e, onde houver piloto de fidelidade, a continência de cada expressão de conferência
geral na base dentro da geral. Relação entre expressão derivada localmente e a
geral é verdadeira por construção e MUST NOT ser exibida como verificada; relação sem as
duas execuções SHALL sair `não medido`.

#### Scenario: Retorno divergente justificado
- **WHEN** uma execução registrada tem retorno diferente dos registros lidos, com
  justificativa
- **THEN** a linha mostra os dois números e a justificativa registrada

#### Scenario: Continência sem piloto
- **WHEN** a ERIC tem só a geral, sem piloto de fidelidade
- **THEN** as relações das complementares com a geral saem `não medido`, com o motivo "derivada
  localmente"

#### Scenario: Conferência fora da geral
- **WHEN** um registro da execução direta de uma complementar na WoS não está na exportação da geral
- **THEN** a relação dessa complementar com a geral sai violada, nomeando o registro

## MODIFIED Requirements

### Requirement: Alcance da fração elegível declarado
O relatório SHALL declarar que a fração elegível estima a fração elegível da perda da
restrição **dentro da geral**, isto é, o custo em elegíveis de restringir a geral à
união das complementares, e não mede elegíveis fora da geral. MUST NOT chamá-la de recall
nem de limite superior da perda.

#### Scenario: Declaração do alcance
- **WHEN** a fração elegível da WoS é exibida
- **THEN** a linha diz que a medida vale dentro da geral, que estima o custo da restrição às complementares e que elegíveis fora da geral não são medidos

### Requirement: Alcance e estado do indicador da lacuna
A linha do indicador SHALL declarar que a medida vale dentro da perda da restrição e da
literatura alcançada e não mede registros fora da geral. Amostra ausente sai `não medido`;
execução da geral defasada sai `defasado`, com a mesma marca dos demais indicadores.

#### Scenario: Declaração do alcance
- **WHEN** o indicador da lacuna da WoS é exibido
- **THEN** a linha diz que a medida vale dentro da perda da restrição e da literatura alcançada

#### Scenario: Amostra ausente
- **WHEN** a ERIC não tem arquivo de sensibilidade
- **THEN** o indicador da ERIC sai `não medido`, nomeando o arquivo

### Requirement: Leitura da faixa pela estimativa
A leitura da regra da faixa de sensibilidade SHALL usar a estimativa, sem intervalo de
Wilson: `restrição admissível` quando a estimativa fica abaixo do limite inferior; `manter a
geral` quando fica acima do limite superior; `inconclusivo` quando fica dentro da faixa.
A linha SHALL mostrar a estimativa e a faixa de decisão.

#### Scenario: Estimativa dentro da faixa
- **WHEN** a amostra da WoS está classificada, a fração elegível é 0,10 e a faixa é
  [0,05; 0,15]
- **THEN** a leitura da regra diz "inconclusivo", com a remissão à análise qualitativa que o
  protocolo prevê

#### Scenario: Estimativa abaixo do limite inferior
- **WHEN** a fração elegível é 0,03 e a faixa é [0,05; 0,15]
- **THEN** a leitura diz que a regra admite restringir a geral às complementares como degrau de precisão

#### Scenario: Estimativa acima do limite superior
- **WHEN** a fração elegível é 0,21 e a faixa é [0,05; 0,15]
- **THEN** a leitura diz que a regra indica manter a geral

#### Scenario: Leitura pela estimativa desligada
- **WHEN** o autoteste desliga a comparação da estimativa com a faixa
- **THEN** o caso "Estimativa abaixo do limite inferior" falha

### Requirement: Execução defasada sinalizada
Indicador calculado sobre execução cujo texto registrado difere do texto vigente da expressão
na base SHALL sair marcado `defasado`, nomeando a execução, e MUST NOT ser comparado ao
limiar. Em expressão particionada, o texto vigente é o de qualquer uma das suas consultas na
fonte da base; execução sem texto registrado também é defasada.
Havendo indicador marcado `defasado`, `indicadores gerar` SHALL gravar o relatório com as
marcas e sair com OK: a defasagem não interrompe o processamento (decisão de 2026-12-12).

#### Scenario: Strings mudaram depois da execução
- **WHEN** o quadro terminológico mudou depois da execução da geral na Scopus
- **THEN** todo indicador da Scopus que lê essa execução — recuperação das sementes, calibração,
  sensibilidade, fração elegível da perda e fidelidade — sai `defasado`, sem leitura da
  regra

#### Scenario: Expressão particionada
- **WHEN** a geral da ERIC é geral em quatro consultas e uma das execuções registradas tem
  texto que não é o de nenhuma consulta vigente da geral
- **THEN** os indicadores da ERIC que leem essa execução saem `defasado`, nomeando-a

#### Scenario: Partição vigente
- **WHEN** cada execução registrada da geral da ERIC tem o texto de uma das consultas vigentes
- **THEN** nenhuma é marcada `defasado`

#### Scenario: Relatório com indicador defasado
- **WHEN** algum indicador do relatório sai `defasado`
- **THEN** `indicadores gerar` grava o relatório com a marca e o código é OK

## REMOVED Requirements

### Requirement: Sensibilidade e fração elegível da diferença
**Reason**: Não há diferença com expressão de controle.
**Migration**: "Perda da restrição e fração elegível".

### Requirement: Indicadores de integridade
**Reason**: Sai a continência da executada na expressão de controle.
**Migration**: "Integridade das execuções na base".
