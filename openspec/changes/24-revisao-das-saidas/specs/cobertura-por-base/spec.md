## MODIFIED Requirements

### Requirement: Consulta acima do teto reprova a base
Com teto numérico, a conferência SHALL medir o comprimento, em caracteres, de cada consulta
executável da base e MUST reprovar só aquela base quando alguma passar do teto, nomeando a
expressão, a consulta, o comprimento e o teto. Consulta executável é cada bloco das
expressões da seção 4, salvo a forma longa e o bloco rotulado como não executado, e cada
consulta da forma curada. Com `nenhum`, a conferência SHALL relatar, sem reprovar, a maior
consulta executável da base, nomeando a expressão e o comprimento; o rótulo da consulta SHALL
aparecer só quando difere do número da expressão.

#### Scenario: Consulta acima do teto
- **WHEN** o procedimento de busca da ERIC declara `teto de caracteres | 1400` e a consulta 4a2 tem 1.450
  caracteres
- **THEN** `buscas validar` reprova a ERIC, nomeando EB4, a consulta 4a2, 1450 e 1400; as demais
  bases não são afetadas

#### Scenario: Consulta no limite
- **WHEN** a maior consulta da base tem exatamente o comprimento do teto declarado
- **THEN** essa dimensão não reprova

#### Scenario: Sem teto
- **WHEN** o procedimento de busca da Scopus declara `teto de caracteres | nenhum`
- **THEN** `buscas validar` relata a maior consulta da Scopus com o comprimento, e o código não
  muda por esse relato

#### Scenario: Rótulo igual ao número da expressão
- **WHEN** a maior consulta da WoS é o bloco de rótulo `4` de EB4
- **THEN** o relato nomeia EB4 e o comprimento, e não traz o rótulo `4`

### Requirement: Cobertura confere as classes de derivação
Para cada classe declarada em `[cobertura] derivacoes`, a conferência SHALL recalcular, a
partir da STR visual, as formas que a base deveria conter: `morfologia` (número e gênero),
`radical` (forma radical declarada), `singular` (forma singular) e `padrao` (variantes de
locução). Forma presente por classe não declarada MUST reprovar a base, nomeando a classe e
o termo. A conferência SHALL relatar a cobertura por classe, sem confundir cobertura com
recall.

Na forma textual, quando todas as facetas da base têm todos os termos e todas as classes
cobertos, sem termo descoberto, o relato SHALL ser uma linha só para a base, nomeando as
facetas e as classes. Quando alguma faceta não está completa, o relato SHALL ser por faceta.
O texto do relato MUST omitir as contagens iguais a zero. Com `--json`, o relato SHALL
continuar por faceta, também quando a base está completa.

#### Scenario: Variante de padrão presente
- **WHEN** a base declara `padrao` e o bloco traz `prática de ensino` para `prática educacional`
- **THEN** a conferência não reprova por essa variante e a relata como cobertura da classe
  `padrao`

#### Scenario: Variante de padrão não declarada
- **WHEN** a base não declara `padrao` e o bloco traz `educational practice` para
  `prática educacional`
- **THEN** a conferência reprova a base, nomeando a classe `padrao` e o termo

#### Scenario: Singular declarado
- **WHEN** a base declara `singular` e o bloco traz `prática educacional` para
  `práticas educacionais`
- **THEN** a conferência não reprova por essa forma

#### Scenario: Cobertura por classe
- **WHEN** a conferência termina e alguma faceta da base não está completa
- **THEN** o relato mostra, por faceta e classe, quantos termos da STR visual estão no bloco,
  quantos foram alcançados e quantos ficaram fora, sem as contagens iguais a zero

#### Scenario: Cobertura completa
- **WHEN** as quatro facetas da WoS têm todos os termos e todas as classes cobertos
- **THEN** a forma textual traz uma só linha de cobertura para a WoS, que nomeia FCT1 a FCT4
  e as classes, e o `--json` traz quatro relatos de cobertura da WoS
