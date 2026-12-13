## MODIFIED Requirements

### Requirement: Flexão indecidível reprova
A palavra cuja terminação a regra não decide sem ambiguidade MUST reprovar a geração da STR
(`geracao-das-strings`) e a geração do procedimento que a usa com plural explícito, nomeando
o termo, o idioma e a terminação. São exemplos o -ão do português, o -s final sem acento, o
-f do inglês, a palavra de classe adjetiva e o termo com conjunção. A reprovação vale até
haver exceção declarada para o termo. A flexão MUST NOT escolher uma das formas possíveis.

#### Scenario: Terminação em -ão
- **WHEN** a STR1 tem `classificação facetada` e não há exceção para o termo
- **THEN** `buscas gerar` reprova, nomeando `classificação facetada`, pt e `-ão`, e não
  grava

#### Scenario: Adjetivo isolado
- **WHEN** a STR2 tem `educational` e não há exceção para o termo
- **THEN** `buscas gerar` reprova, nomeando `educational`, en e a classe adjetiva

#### Scenario: Adjetivo isolado em português
- **WHEN** a STR2 tem `educacional` em pt e não há exceção para o termo
- **THEN** `buscas gerar` reprova, nomeando `educacional`, pt e a classe adjetiva; o
  adjetivo que segue o núcleo numa locução (`modelo conceitual`) não é recusado

#### Scenario: Indecidível na geração da STR
- **WHEN** o QT1 traz `classificação facetada` e não há exceção para o termo
- **THEN** `expressoes gerar` reprova, nomeando `classificação facetada`, pt e `-ão`, antes de
  qualquer base ser composta
