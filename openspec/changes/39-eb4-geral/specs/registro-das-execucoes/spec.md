## ADDED Requirements

### Requirement: Expressão registrada declarada no protocolo
A `expressao` de toda execução registrada, em qualquer `estado`, SHALL ser uma expressão
declarada na tabela de expressões do protocolo. Execução de expressão ausente do protocolo MUST
reprovar `buscas validar` com DADOS, nomeando a base, a execução e a expressão, e remetendo à
migração do registro. `buscas importar` MUST recusar com USO a expressão ausente do protocolo,
sem gravar.

#### Scenario: Execução de expressão retirada
- **WHEN** o `execucoes.toml` da WoS tem uma execução cuja `expressao` o protocolo não declara
- **THEN** `buscas validar` reprova com DADOS, nomeando a WoS, a execução e a expressão

#### Scenario: Importação de expressão ausente
- **WHEN** se executa `buscas importar` na WoS com uma expressão que o protocolo não declara
- **THEN** o comando sai com USO, nomeando as expressões do protocolo, e nada é gravado

#### Scenario: Registro migrado
- **WHEN** toda execução registrada nomeia uma expressão declarada no protocolo
- **THEN** `buscas validar` não reprova por expressão
