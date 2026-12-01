# Spec Delta

## MODIFIED Requirements

### Requirement: Comandos e opções citados
Todo caminho de comando em uma linha `Script:` SHALL existir no parser; toda opção longa
MUST existir para aquele caminho. Todo comando do parser MUST ser citado ou declarado
transversal. Placeholders como `SIGLA`, `BASE`, `EXPRESSAO` e `ARQUIVO` MUST ser ignorados
como comando. Caminho ou opção inexistente MUST reprovar.

#### Scenario: Comando inexistente
- **WHEN** um passo cita `python3 -m rsl busca inexistente`
- **THEN** a conferência reprova, nomeando o caminho e o passo

#### Scenario: Opção inexistente
- **WHEN** um passo cita `python3 -m rsl termos validar --opcao-que-nao-existe`
- **THEN** a conferência reprova, nomeando a opção

#### Scenario: Placeholder não é comando
- **WHEN** a sinopse é `python3 -m rsl procedimentos gerar [--gravar] SIGLA`
- **THEN** `SIGLA` não é tratado como comando nem como opção

#### Scenario: Comando não citado
- **WHEN** `projeto pendencias` existe no parser e não é citado nem declarado transversal
- **THEN** a conferência reprova, nomeando o comando não integrado
