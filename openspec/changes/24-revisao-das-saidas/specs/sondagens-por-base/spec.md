## MODIFIED Requirements

### Requirement: Sondagem declarada em roteiro executável
Cada `[[sondagens]]` da fonte da base SHALL ter os campos que a gramática declara: `id`
(`SDn`, em sequência por base), `elementos` (elementos de `[[sintaxe]]` ou regras de
`[[regras_de_montagem]]` da mesma fonte), `objetivo`, `pre_requisitos`, `consultas`,
`passos`, `observar` e `leituras`; `depende_de` e `apura` são opcionais. O campo ausente, o
campo desconhecido ou o elemento que não existe, MUST reprovar a base com
PROTOCOLO_ILEGIVEL, nomeando a sondagem e o campo.

#### Scenario: Elemento inexistente
- **WHEN** a SD2 da WoS aponta o elemento "Proximidade entre frases", que não está em
  `[[sintaxe]]`
- **THEN** a leitura da WoS reprova, nomeando SD2 e o elemento

#### Scenario: Campo fora do conjunto no roteiro
- **WHEN** a SD1 da WoS declara campo fora do conjunto
- **THEN** a leitura da WoS reprova com PROTOCOLO_ILEGIVEL, nomeando SD1 e o campo
  desconhecido

## ADDED Requirements

### Requirement: O que a sondagem apura
O campo `apura` da sondagem SHALL aceitar `"sintaxe"` ou `"retorno"`; ausente, vale
`"sintaxe"`. Outro valor MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando a sondagem e o
domínio. A sondagem com `apura = "retorno"` mede volume e MUST ter `elementos` vazio; com
elemento, MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando a sondagem. `buscas validar`
SHALL relatar como sem elemento só a sondagem de sintaxe com `elementos` vazio.

#### Scenario: Sondagem de retorno sem elemento
- **WHEN** a SD9 da WoS declara `apura = "retorno"` e `elementos = []`
- **THEN** `buscas validar` não relata a SD9

#### Scenario: Sondagem de sintaxe sem elemento
- **WHEN** a SD9 da WoS não declara `apura` e tem `elementos = []`
- **THEN** `buscas validar` relata a SD9 como sondagem sem elemento, e o código não muda por
  esse relato

#### Scenario: Sondagem de retorno com elemento
- **WHEN** a SD9 da WoS declara `apura = "retorno"` e lista um elemento
- **THEN** a leitura da WoS reprova com PROTOCOLO_ILEGIVEL, nomeando SD9

#### Scenario: Valor fora do domínio
- **WHEN** a SD9 da WoS declara `apura = "volume"`
- **THEN** a leitura da WoS reprova com PROTOCOLO_ILEGIVEL, nomeando SD9 e o domínio de `apura`

### Requirement: Autoteste prova o campo apura
O autoteste SHALL provar os quatro cenários de "O que a sondagem apura", e SHALL falhar se a
reprovação da sondagem de retorno com elemento for desligada.

#### Scenario: Reprovação desligada
- **WHEN** a reprovação da sondagem de retorno com elemento é desligada
- **THEN** o caso da sondagem de retorno com elemento falha
