# Spec Delta

## MODIFIED Requirements

### Requirement: Conferência das sondagens isolada do registro das execuções
A conferência do arquivo de sondagens, das citações de sondagem e da exportação das
sondagens SHALL ler só o arquivo de sondagens, a fonte e a exportação em
`[dados] temporarios`. O resultado dela MUST NOT mudar com a presença, a ausência ou a
validade do registro das execuções (`[dados] registro`), e o problema desse registro MUST NOT
ser atribuído às sondagens. O `id` de cada resultado SHALL ter a forma de resultado de
sondagem que a gramática declara; fora dela, reprova só aquela base.

#### Scenario: Registro das execuções ausente
- **WHEN** `data/consulta_bases.json` não existe e o arquivo de sondagens está em dia com as
  fontes
- **THEN** `dados conferir` não relata problema de sondagem; o único problema é a falta do
  registro das execuções

#### Scenario: Id fora da forma
- **WHEN** um resultado de BD1 no arquivo de sondagens tem `id = "EX9"`
- **THEN** `dados conferir` reprova a WoS, nomeando o resultado e a forma exigida
