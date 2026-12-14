## ADDED Requirements

### Requirement: Lotes de uma consulta coerentes
As execuções ativas da mesma base, da mesma expressão e com o mesmo texto de consulta são
lotes da exportação de uma só consulta. `buscas validar` SHALL reprovar, com DADOS e nomeando
as execuções, o grupo de lotes em que o retorno declarado não é o mesmo em todos ou em que a
soma de `registros_lidos` difere do retorno. Execução única no grupo MUST NOT ser reprovada por
esta regra. Consultas diferentes de uma expressão particionada são grupos distintos.

#### Scenario: Retorno divergente entre lotes
- **WHEN** a EB5 da WoS tem seis lotes ativos com o mesmo texto, um com retorno 3 848 e 50
  registros lidos e cinco com retorno 4 798 e registros lidos que somam 4 798
- **THEN** `buscas validar` reprova com DADOS, nomeia o grupo e as execuções, e diz que os
  registros lidos somam 4 848 para o retorno de 4 798

#### Scenario: Lotes coerentes
- **WHEN** os oito lotes ativos de uma consulta da ERIC têm retorno 1 515 e registros lidos
  que somam 1 515
- **THEN** `buscas validar` não reprova o grupo

#### Scenario: Expressão particionada
- **WHEN** a EB4 da ERIC tem quatro execuções ativas com textos diferentes e retornos 67, 10,
  7 e 0
- **THEN** cada execução é um grupo próprio, e nenhuma é reprovada por esta regra

#### Scenario: Autoteste dos lotes
- **WHEN** o autoteste injeta um lote com retorno diferente dos demais da mesma consulta
- **THEN** o caso reprova com DADOS; com a conferência desligada, o caso falha
