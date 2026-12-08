# Spec Delta

## MODIFIED Requirements

### Requirement: Autoteste único
`python3 -m rsl autoteste executar` SHALL executar, numa só chamada, todos os autotestes do
projeto, inclusive a prova da composição da derivação, e informar a contagem de cada grupo.
Por padrão, a saída SHALL listar só as falhas, os casos não executados e o resumo por grupo;
`--detalhado` SHALL listar também cada caso aprovado.

#### Scenario: Composição incluída
- **WHEN** se executa `python3 -m rsl autoteste executar`
- **THEN** o resumo traz os casos da prova da composição ao lado dos demais grupos

#### Scenario: Saída silenciosa
- **WHEN** se executa `python3 -m rsl autoteste executar` sem `--detalhado`
- **THEN** a saída não lista caso aprovado e o resumo traz a contagem de cada grupo

#### Scenario: Saída detalhada
- **WHEN** se executa `python3 -m rsl autoteste executar --detalhado`
- **THEN** cada caso aprovado é listado, além das falhas e do resumo

#### Scenario: Ajuda do autoteste
- **WHEN** se executa `python3 -m rsl autoteste executar -h`
- **THEN** a ajuda mostra `--detalhado`, `--grupo` e `--tempo`, e diz que o escopo reduzido
  termina PARCIAL

## ADDED Requirements

### Requirement: Escopo reduzido do autoteste
`python3 -m rsl autoteste executar --grupo CHAVE` SHALL executar só os grupos cuja chave é
`CHAVE`, como impressa no resumo, mantendo o portão de coerência inicial, e SHALL terminar
PARCIAL quando não houver falha, informando quantos grupos ficaram fora. Chave inexistente
SHALL terminar USO, sem executar caso.

#### Scenario: Grupo selecionado
- **WHEN** se executa `python3 -m rsl autoteste executar --grupo CHAVE`
- **THEN** só os grupos dessa chave são executados e a saída informa o escopo reduzido

#### Scenario: Grupo com falha
- **WHEN** um grupo selecionado tem caso que falha
- **THEN** a saída termina REPROVADO, e não PARCIAL

#### Scenario: Chave inexistente
- **WHEN** `CHAVE` não corresponde a nenhuma chave do resumo
- **THEN** a saída termina USO e nenhum caso é executado

### Requirement: Custo por grupo do autoteste
`python3 -m rsl autoteste executar --tempo` SHALL relatar o tempo decorrido de cada grupo e o
total, sem alterar o resultado, a contagem nem o código de saída.

#### Scenario: Relato de tempo
- **WHEN** se executa `python3 -m rsl autoteste executar --tempo`
- **THEN** cada grupo traz o seu tempo e a saída traz o total
