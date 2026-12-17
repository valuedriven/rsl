## ADDED Requirements

### Requirement: STR de exclusão
Com termo em `[excluidos]`, a STR esperada de exclusão, de id `STRX` e `faceta = "excluidos"`,
SHALL conter todo termo da seção, nos idiomas do quadro, uma única vez, com as formas de plural
(requisito "STR traz o plural por regra"), na ordem dos idiomas do quadro e, dentro do idioma,
na ordem da seção. Ela segue as regras da STR visual de faceta e SHALL ser conferida e gravada
como as demais, por `protocolo validar --expressoes` e por `expressoes gerar`. Sem termo
excluído, a STR de exclusão MUST NOT existir, e a STRX gravada reprova, com a ação de regravar
as strings.

#### Scenario: Termo excluído acrescentado
- **WHEN** o pesquisador acrescenta `child rearing` a `[excluidos]`, em `en`
- **THEN** `expressoes gerar` mostra a STRX a acrescentar, com `"child rearing"`, e
  `expressoes gerar --gravar` a grava

#### Scenario: Seção esvaziada
- **WHEN** `[excluidos]` fica vazia e o arquivo de expressões ainda traz a STRX
- **THEN** `protocolo validar --expressoes` reprova, nomeando a STRX a retirar

### Requirement: Exclusão em toda expressão
Com a STR de exclusão presente, toda expressão do protocolo, inclusive a de controle, SHALL
valer como a sua composição seguida de `AND NOT (STRX)`. A exclusão é implícita: a
`composicao` gravada MUST NOT citar a STRX, e a que a cita reprova com PROTOCOLO_ILEGIVEL,
nomeando a expressão. A leitura legível do protocolo e o relato SHALL mostrar a exclusão
junto de cada expressão.

#### Scenario: Exclusão nas cinco expressões
- **WHEN** a STRX existe e a EB4 é `STR1 AND STR2 AND (STR3 OR STR4)`
- **THEN** a EB4 vale como `STR1 AND STR2 AND (STR3 OR STR4) AND NOT (STRX)`, e a EB5 como
  `STR1 AND STR2 AND NOT (STRX)`

#### Scenario: Composição cita a STRX
- **WHEN** a composição de EB4 traz `AND NOT STRX`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a EB4 e dizendo que a exclusão
  é aplicada pela geração
