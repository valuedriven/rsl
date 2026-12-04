# Spec Delta

## ADDED Requirements

### Requirement: Cobertura lexical das sementes pelas facetas âncora
`aderencia ensaiar` SHALL imprimir, para cada faceta âncora e para a conjunção de todas as
âncoras, o número e a proporção de sementes com ao menos um termo da STR de cada faceta
exigida no título, nas palavras-chave ou no resumo, sobre todas as sementes, e a mesma conta
restrita ao título.

#### Scenario: Âncoras do protocolo atual
- **WHEN** o protocolo declara FCT1 e FCT2 como âncoras
- **THEN** o ensaio imprime uma linha para FCT1 e uma para FCT1 AND FCT2, cada uma com
  numerador, denominador e proporção

#### Scenario: Denominador é o conjunto inteiro
- **WHEN** uma semente não tem termo da STR de uma faceta exigida
- **THEN** ela entra no denominador da composição e não no numerador

#### Scenario: Conta pelos três campos e só pelo título
- **WHEN** a semente tem o termo da faceta apenas no resumo
- **THEN** ela entra na conta pelos três campos e não entra na conta só pelo título

#### Scenario: Semente fora da composição
- **WHEN** uma semente não satisfaz uma composição âncora
- **THEN** o relato a lista nessa composição e indica se ela está alinhada à faceta em
  `alinhamento_facetas`

#### Scenario: Distinção da aderência
- **WHEN** o ensaio imprime a cobertura lexical
- **THEN** o relato diz que a medida não é a aderência de `aderencia medir` e não a compara
  ao limiar de aderência

#### Scenario: Composição de uma âncora
- **WHEN** só uma faceta âncora é exigida
- **THEN** a semente satisfaz a composição com ao menos um termo da STR dessa faceta em
  qualquer dos três campos

#### Scenario: Composição de todas as âncoras
- **WHEN** todas as facetas âncora são exigidas
- **THEN** a semente só satisfaz a composição se tiver ao menos um termo da STR de cada uma
  delas em qualquer dos três campos
