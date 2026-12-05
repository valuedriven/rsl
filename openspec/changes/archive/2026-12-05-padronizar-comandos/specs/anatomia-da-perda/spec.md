# Spec Delta

## MODIFIED Requirements

### Requirement: Restrição por DOI declarada na fonte
A fonte de cada base SHALL poder declarar, em `[composicao]`, o campo opcional `doi`: o
modelo da restrição a um DOI, com o marcador `{doi}`. O código MUST NOT conter a forma da
restrição de nenhuma base. Modelo sem `{doi}` reprova a leitura da base com
PROTOCOLO_ILEGIVEL.

#### Scenario: Modelo declarado
- **WHEN** a fonte da Scopus declara `doi = "DOI({doi})"`
- **THEN** a restrição ao DOI `10.1111/exsy.12246` é `DOI(10.1111/exsy.12246)`

#### Scenario: Modelo sem marcador
- **WHEN** a fonte da WoS declara `doi = "DO="`
- **THEN** a leitura da WoS reprova com PROTOCOLO_ILEGIVEL, nomeando `composicao` e `doi`

#### Scenario: Campo na gramática
- **WHEN** se executa `gramatica mostrar`
- **THEN** `[composicao]` traz o campo `doi`, opcional, com a exigência do marcador

### Requirement: Resultado de cada nível submetido
Com resultado, o comando SHALL exigir, para cada nível submetido, `--retorno NIVEL RETORNO`
e, com RETORNO maior que zero, `--exportacao NIVEL ARQUIVO`, além de `--data-hora` ISO 8601.
Os registros lidos de cada exportação SHALL ser iguais a RETORNO. Falta, sobra ou divergência sai com DADOS,
sem gravar.

#### Scenario: Nível sem resultado
- **WHEN** o nível 3 devolve zero e se passa `--retorno 3 0` sem exportação
- **THEN** o nível 3 conta como vazio

#### Scenario: Exportação que não confere
- **WHEN** se passa `--retorno 1 5` e a exportação do nível 1 tem 4 registros
- **THEN** o comando sai com DADOS, nomeando o nível, o retorno e os registros lidos

#### Scenario: Nível faltando
- **WHEN** falta `--retorno` de um nível submetido
- **THEN** o comando sai com DADOS, nomeando o nível

#### Scenario: Data e hora faltando
- **WHEN** se passam os retornos e as exportações sem `--data-hora`
- **THEN** o comando sai com DADOS, nomeando `--data-hora`, sem gravar
