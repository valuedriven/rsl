## MODIFIED Requirements

### Requirement: Corpus da derivação é a executada
`expressoes derivar`, o conjunto derivado de `fidelidade medir` e `recuperacao medir` SHALL
ler só as execuções registradas da expressão executada. As execuções da sonda e das
expressões de conferência MUST NOT entrar nos registros, nas contagens, na ordem de
triagem nem na recuperação das sementes que decide a passagem. `recuperacao medir` SHALL
ler, à parte, as execuções da sonda para a recuperação informativa da sonda.
`sensibilidade medir` SHALL continuar lendo a executada e a sonda.

#### Scenario: Registro só da sonda
- **WHEN** a base tem EB4 e EB5 registradas, e um registro está só na exportação da EB5
- **THEN** esse registro não aparece em `registros.csv` nem em `ordem_triagem.csv`, e a
  contagem da executada em `contagens_busca.csv` é igual ao número de registros únicos da
  EB4

#### Scenario: Semente só na sonda
- **WHEN** uma semente aparece só na exportação da EB5
- **THEN** `recuperacao medir` não a conta como recuperada na recuperação da executada, que
  decide a passagem, e a conta como recuperada na recuperação informativa da sonda

#### Scenario: Execução direta da expressão de conferência
- **WHEN** a EB2 está registrada com exportação própria
- **THEN** `expressoes derivar` não lê essa exportação, e as contagens brutas não a somam;
  `fidelidade medir <base> EB2 <arquivo>` lê o arquivo como execução direta e compara
  com o conjunto derivado da EB4 da mesma base

#### Scenario: Sensibilidade inalterada
- **WHEN** a base tem EB4 e EB5 registradas
- **THEN** `sensibilidade medir` mede a perda da EB5 para a EB4 como antes

### Requirement: Recuperação das sementes relatada sobre o conjunto
A recuperação das sementes SHALL relatar a recuperação do conjunto-semente com um único numerador e
denominador e SHALL compará-la ao limiar de recuperação das sementes, identificando-a como a que decide a
passagem. `recuperacao medir` SHALL relatar também, à parte, a recuperação do conjunto-semente na sonda,
com o mesmo casamento, numerador e denominador, identificada como informativa; ela MUST NOT decidir a
passagem nem alterar o código de saída.

#### Scenario: Relato único
- **WHEN** há 10 sementes, das quais 8 recuperadas
- **THEN** o relato mostra 8/10, comparado ao limiar, como a recuperação das sementes que decide a
  passagem

#### Scenario: Abaixo do limiar
- **WHEN** a recuperação do conjunto fica abaixo do limiar
- **THEN** o relato declara a recuperação das sementes abaixo do limiar

#### Scenario: Recuperação informativa da sonda
- **WHEN** há 10 sementes, 8 recuperadas na executada e 9 na sonda
- **THEN** o relato mostra 8/10 como a que decide a passagem e 9/10 como recuperação
  informativa da sonda, e o código de saída é o mesmo que sem a sonda

#### Scenario: Sonda sem execução registrada
- **WHEN** nenhuma execução da sonda está registrada
- **THEN** o relato declara a recuperação da sonda não medida, sem número, e a da executada é
  relatada e decide a passagem como antes

## ADDED Requirements

### Requirement: Recuperação das sementes na execução mais recente
`recuperacao medir` SHALL ler, em cada base e para cada expressão (executada e sonda), só a
execução mais recente: as execuções registradas e ativas com a maior data e hora, que formam
as partes de uma mesma execução. As execuções ativas da mesma base e expressão com data e
hora anterior MUST NOT entrar na medição e SHALL aparecer no relato como deixadas de fora,
com o motivo "anterior à execução mais recente". O relato SHALL trazer a data e hora
de cada execução lida e deixada de fora.

#### Scenario: Reexecução da executada
- **WHEN** a WoS tem a EB4 registrada e ativa em 2026-12-03T22:00 e em 2026-12-04T19:52
- **THEN** só a de 2026-12-04T19:52 entra na recuperação, e a de 2026-12-03T22:00 aparece
  deixada de fora como anterior à execução mais recente, com a sua data e hora

#### Scenario: Execução em partes
- **WHEN** a EB5 da ERIC está registrada em nove partes com a mesma data e hora
- **THEN** as nove partes entram na recuperação da sonda, cada uma listada com a data e hora

### Requirement: Data e hora das execuções da recuperação das sementes
`recuperacao medir` SHALL comparar as datas e horas como instantes, tomando o fuso local para a
que não o declara. Execução ativa da executada ou da sonda sem data e hora legível MUST
reprovar com DADOS, nomeando a execução.

#### Scenario: Data e hora com e sem fuso
- **WHEN** uma execução registra a data e hora sem fuso e outra da mesma base e expressão
  com fuso
- **THEN** a comparação usa o fuso local para a que não o declara, e a mais recente é a
  de instante posterior

#### Scenario: Data e hora ilegível
- **WHEN** uma execução ativa da executada ou da sonda não tem data e hora legível
- **THEN** o comando sai com DADOS, nomeando a execução
