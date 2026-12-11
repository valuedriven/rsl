## MODIFIED Requirements

### Requirement: Autoteste único
`python3 -m rsl projeto validar --autoteste` SHALL executar, numa só chamada, todos os autotestes do
projeto, inclusive a prova da composição da derivação. Por padrão, a saída SHALL trazer só
uma linha por grupo, com o nome do grupo e o seu resultado, os casos que falharam, sob o
grupo deles, e a conclusão. `--verbose` SHALL listar as falhas, os casos não executados e o
resumo por grupo, com a contagem de cada grupo; `--detalhado` SHALL implicar `--verbose` e
listar também cada caso aprovado.

#### Scenario: Composição incluída
- **WHEN** se executa `python3 -m rsl projeto validar --autoteste --verbose`
- **THEN** o resumo traz os casos da prova da composição ao lado dos demais grupos

#### Scenario: Saída silenciosa
- **WHEN** se executa `python3 -m rsl projeto validar --autoteste` sem `--verbose` e sem
  `--detalhado`
- **THEN** a saída traz uma linha por grupo, com o nome e o resultado, e a conclusão, sem
  caso aprovado, sem caso não executado e sem contagem por grupo
- **AND** um caso que falhou aparece sob o grupo dele

#### Scenario: Saída verbosa
- **WHEN** se executa `python3 -m rsl projeto validar --autoteste --verbose`
- **THEN** a saída lista as falhas, os casos não executados e o resumo com a contagem de
  cada grupo, sem caso aprovado

#### Scenario: Saída detalhada
- **WHEN** se executa `python3 -m rsl projeto validar --autoteste --detalhado`
- **THEN** cada caso aprovado é listado, além das falhas e do resumo

#### Scenario: Ajuda do autoteste
- **WHEN** se executa `python3 -m rsl projeto validar --autoteste -h`
- **THEN** a ajuda mostra `--verbose`, `--detalhado`, `--grupo` e `--tempo`, e diz que o
  escopo reduzido termina PARCIAL
