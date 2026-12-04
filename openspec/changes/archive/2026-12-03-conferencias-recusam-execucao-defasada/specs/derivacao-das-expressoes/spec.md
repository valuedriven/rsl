## ADDED Requirements

### Requirement: Fidelidade recusa execução defasada
`conferencia fidelidade` MUST recusar com REPROVADO, antes de gravar as divergências, quando
alguma execução lida está defasada: as da executada que formam o conjunto derivado e, sem
ARQUIVO, as da execução direta. Defasada é a execução com texto registrado diferente do
texto vigente da expressão na fonte da base, ou sem texto registrado. A recusa SHALL nomear
base, expressão, execução e motivo.

#### Scenario: Executada defasada
- **WHEN** a EB4 da WoS está registrada com o texto de antes da mudança das STRs e se
  executa `conferencia fidelidade wos EB2`
- **THEN** o comando sai com REPROVADO, nomeia a EB4 da WoS e o motivo, e não imprime a
  divergência nem grava `tmp/fidelidade_wos_eb2.csv`

#### Scenario: Execução direta defasada
- **WHEN** a EB4 da WoS está vigente, a EB2 registrada não, e não se dá arquivo
- **THEN** o comando sai com REPROVADO, nomeando a EB2 da WoS

#### Scenario: Arquivo explícito
- **WHEN** se dá ARQUIVO e a EB4 da base está vigente
- **THEN** o arquivo é lido como execução direta sem conferência de texto, e a fidelidade é
  medida como antes da mudança

#### Scenario: Arquivo explícito com a executada defasada
- **WHEN** se dá ARQUIVO e a EB4 da base está defasada
- **THEN** o comando sai com REPROVADO, nomeando a EB4

### Requirement: Autoteste prova a recusa da defasagem na fidelidade
O autoteste SHALL provar, com exportações sintéticas, que `conferencia fidelidade` recusa a
executada defasada e a execução direta defasada sem gravar, e aceita as vigentes; cada caso
MUST falhar com a guarda desligada.

#### Scenario: Guarda desligada
- **WHEN** a guarda da defasagem é desligada
- **THEN** o caso da executada com texto diferente do vigente falha, porque o comando grava o
  arquivo de divergências
