## MODIFIED Requirements

### Requirement: Sete seções do procedimento
O esqueleto do procedimento SHALL ter, nesta ordem, as seções: 1. estado de verificação da
sintaxe e capacidades; 2. critérios de elegibilidade e sua implementação; 3. strings por
faceta e declaração de cobertura; 4. expressões e consultas operacionais; 5. conjunto-semente
e procedimento de recuperação das sementes; 6. instruções de execução, exportação, registro, variantes e
ressalvas; 7. sondagens pendentes e registradas.

#### Scenario: Títulos e ordem
- **WHEN** se gera o procedimento de qualquer base
- **THEN** os títulos de nível 2 são os sete acima, nessa ordem, cada um com o seu número

#### Scenario: Como executar na §6
- **WHEN** se gera o procedimento da WoS
- **THEN** "Como executar" e "Variantes previstas" vêm na §6, antes das ressalvas, e a §4
  traz só a composição, a tabela de execução e os blocos das expressões

#### Scenario: Sondagens na §7
- **WHEN** a WoS tem a SD9 sem resultado, sem sustentar capacidade usada pela estratégia, e
  oito sondagens registradas
- **THEN** a §7 traz `### Sondagens a executar` com a SD9 e `### Sondagens registradas` com
  as oito, e a §1 traz só a tabela de sintaxe e a de capacidades
