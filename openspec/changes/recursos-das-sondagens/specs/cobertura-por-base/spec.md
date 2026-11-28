# Spec Delta — cobertura-por-base

## ADDED Requirements

### Requirement: Citação de sondagem resolve no arquivo de sondagens
A citação `BDn/<id>` cujo `id` tem a forma de resultado de sondagem da gramática SHALL
resolver só em `bases.BDn.sondagens` do arquivo de sondagens, e MUST NOT depender do registro
das execuções. Toda menção ao arquivo de sondagens na fonte SHALL trazer a citação. A
conferência MUST reprovar só aquela base, nomeando a referência, nos casos dos cenários.

#### Scenario: Citação em prosa
- **WHEN** `notas_sintaxe.md` da BRAPCI diz "apurada por medição, com as sondagens em
  `data/sondagens.json` (BD4)"
- **THEN** `dados conferir` reprova a BRAPCI pela falta do identificador, e as demais bases
  não são afetadas

#### Scenario: Citação de sondagem registrada
- **WHEN** um elemento da WoS cita `BD1/sd1-2026-12-02` e o arquivo de sondagens tem esse
  `id` em `bases.BD1.sondagens`
- **THEN** essa dimensão não reprova, ainda que o registro das execuções não exista

#### Scenario: Sondagem citada inexistente
- **WHEN** a fonte da Scopus cita `BD2/sd5-2026-11-25` e o arquivo de sondagens não tem esse
  `id` em BD2
- **THEN** `dados conferir` reprova a Scopus, nomeando a referência e o arquivo de sondagens

#### Scenario: Sondagem citada só no registro das execuções
- **WHEN** a fonte da Scopus cita `BD2/sd5-2026-11-25`, o registro das execuções tem uma
  entrada com esse `id` e o arquivo de sondagens não
- **THEN** `dados conferir` reprova a Scopus: a citação de sondagem não resolve no registro
  das execuções

#### Scenario: Sondagem de outra base
- **WHEN** um elemento da ERIC cita `BD1/sd1-2026-11-25`
- **THEN** `dados conferir` reprova a ERIC, nomeando a citação de outra base

#### Scenario: Arquivo de sondagens ausente
- **WHEN** a fonte cita `BD3/sd8-2026-11-26` e `data/sondagens.json` não existe
- **THEN** `dados conferir` reprova aquela base pela citação sem lastro

#### Scenario: Registro das execuções ausente
- **WHEN** `data/execucoes.json` não existe e toda citação de sondagem da fonte resolve no
  arquivo de sondagens
- **THEN** nenhuma citação de sondagem reprova; a falta do registro das execuções é problema
  do registro, relatado por ele
