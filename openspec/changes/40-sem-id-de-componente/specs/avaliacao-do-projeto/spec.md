## MODIFIED Requirements


### Requirement: Rubrica validada contra o projeto
A avaliação SHALL reprovar, com REPROVADO, critério que cite componente inexistente no
protocolo, verificação inexistente no registro de verificações, peso negativo, seção sem
critério ou faixa fora de ordem. A mensagem MUST nomear o critério e o elemento inválido.

#### Scenario: Componente inexistente
- **WHEN** uma seção cita uma faceta fora da tabela de facetas do protocolo
- **THEN** a avaliação termina com REPROVADO, nomeando a faceta e a seção

#### Scenario: Verificação inexistente
- **WHEN** um critério cita uma verificação que o código não implementa
- **THEN** a avaliação termina com REPROVADO, nomeando o critério e a verificação

#### Scenario: Peso inválido
- **WHEN** uma seção tem peso zero ou negativo
- **THEN** a avaliação termina com REPROVADO, nomeando a seção

#### Scenario: Rubrica válida
- **WHEN** todos os componentes e verificações existem e os pesos são válidos
- **THEN** a avaliação prossegue e produz o índice
