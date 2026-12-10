# Spec Delta

## MODIFIED Requirements

### Requirement: Conferência das sondagens isolada do registro das execuções
A conferência dos resultados de sondagem, das citações de sondagem e da exportação das
sondagens SHALL ler só o `sondagens.toml` e o `adaptador.toml` da base e a exportação em
`[temporarios] pasta`. O resultado dela MUST NOT mudar com a presença, a ausência ou a
validade do registro das execuções (`execucoes.toml` da pasta da base), e o problema desse
registro MUST NOT ser atribuído às sondagens. O `id` de cada resultado SHALL ter a forma de
resultado de sondagem que a gramática declara; fora dela, reprova só aquela base.

#### Scenario: Registro das execuções ausente
- **WHEN** nenhuma base tem `execucoes.toml` e os resultados de sondagem estão em forma
- **THEN** `dados validar` não relata problema de sondagem, e a ausência do registro das
  execuções não reprova

#### Scenario: Id fora da forma
- **WHEN** um resultado da WoS tem `id = "EX9"`
- **THEN** `dados validar` reprova a WoS, nomeando o resultado e a forma exigida
