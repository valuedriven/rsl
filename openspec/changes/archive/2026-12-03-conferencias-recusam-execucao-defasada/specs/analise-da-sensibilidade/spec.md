## ADDED Requirements

### Requirement: Sensibilidade recusa execução defasada
`conferencia sensibilidade` MUST recusar com REPROVADO a base em que alguma execução lida da
executada ou da sonda está defasada: texto registrado diferente do texto vigente da expressão
na fonte da base, ou sem texto registrado. A recusa SHALL vir antes de qualquer gravação e
nomear base, expressão, execução e motivo, com a ação que a corrige. Sem base, as demais
bases SHALL ser processadas, e o código de saída é o mais grave.

#### Scenario: Strings mudaram depois da execução
- **WHEN** a EB4 e a EB5 da Scopus estão registradas com o texto de antes da mudança das STRs
  e se executa `conferencia sensibilidade scopus`
- **THEN** o comando sai com REPROVADO, nomeia a Scopus, a EB4 e a EB5, as execuções e o
  motivo "texto diferente do vigente", remete à reexecução e à importação, e não imprime a
  perda nem a fração elegível

#### Scenario: Classificação preservada na recusa
- **WHEN** a recusa acontece e `analise/sensibilidade_scopus.toml` tem entradas classificadas
- **THEN** o arquivo fica byte a byte como estava, e a leitura e a perda em `tmp/` não são
  regravadas

#### Scenario: Só a sonda defasada
- **WHEN** a EB4 da WoS tem o texto vigente e a EB5 não
- **THEN** o comando sai com REPROVADO, nomeando só a EB5 da WoS

#### Scenario: Execução sem texto registrado
- **WHEN** uma execução da EB5 da WoS não tem texto registrado
- **THEN** o comando sai com REPROVADO, com o motivo "sem texto registrado"

#### Scenario: Uma base defasada entre várias
- **WHEN** a WoS está vigente, a Scopus está defasada e se executa `conferencia
  sensibilidade` sem base
- **THEN** a WoS é medida e gravada normalmente, a Scopus é recusada, e o comando sai com
  REPROVADO

#### Scenario: Execuções vigentes
- **WHEN** as execuções da EB4 e da EB5 da base têm o texto vigente
- **THEN** a medida e a gravação são as de antes da mudança

### Requirement: Simulação recusa execução defasada
`conferencia simular` MUST recusar com REPROVADO, antes de qualquer gravação, a base em que
alguma execução lida da executada ou da sonda está defasada, pelo mesmo critério e com o
mesmo relato de `conferencia sensibilidade`.

#### Scenario: Perda de execução antiga
- **WHEN** a amostra da Scopus está classificada e a EB5 registrada tem texto diferente do
  vigente
- **THEN** `conferencia simular scopus` sai com REPROVADO, nomeando a execução e o motivo, e
  não grava `tmp/candidatos_scopus.csv`

#### Scenario: Recusa antes da amostra
- **WHEN** a execução está defasada e a amostra está incompleta
- **THEN** o comando sai com REPROVADO pela defasagem, sem chegar a ler a amostra

### Requirement: Autoteste prova a recusa da defasagem nas conferências da sonda
O autoteste SHALL provar, com exportações sintéticas, que `conferencia sensibilidade` e
`conferencia simular` recusam a execução defasada e a sem texto sem gravar, e que aceitam a
vigente; cada caso MUST falhar com a guarda desligada.

#### Scenario: Guarda desligada
- **WHEN** a guarda da defasagem é desligada
- **THEN** o caso da execução com texto diferente do vigente falha, porque o comando grava o
  arquivo de sensibilidade
