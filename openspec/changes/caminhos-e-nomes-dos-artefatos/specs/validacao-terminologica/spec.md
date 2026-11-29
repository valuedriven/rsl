# Spec Delta

## MODIFIED Requirements

### Requirement: Planilha de validação nomeada pela configuração
Os caminhos e nomes dos dois registros da validação SHALL vir do `config.toml`:
`[dados] validacao`, para as decisões, e `[dados] consulta_terminologica`, para o resultado
técnico. No projeto, eles são `data/validacao_terminologica.toml` e
`data/consultas_terminologicas.json`.

#### Scenario: Arquivo de decisões
- **WHEN** a configuração é a do projeto
- **THEN** o arquivo de decisões se chama `validacao_terminologica.toml`

#### Scenario: Resultado técnico
- **WHEN** a configuração é a do projeto
- **THEN** o resultado técnico se chama `consultas_terminologicas.json`

#### Scenario: Grafia corrigida
- **WHEN** se procura `termologica` em `src/`, no `config.toml`, no README e nas skills
- **THEN** não há ocorrência

#### Scenario: Caminho alterado
- **WHEN** o pesquisador muda `[dados] validacao` ou `[dados] consulta_terminologica`
- **THEN** o comando seguinte usa o caminho novo, sem alteração de código, e o caminho
  antigo não é lido
