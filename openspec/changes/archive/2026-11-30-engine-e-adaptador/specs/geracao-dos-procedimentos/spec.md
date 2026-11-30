# Spec Delta

## MODIFIED Requirements

### Requirement: Composição dos blocos a partir da STR
O bloco de string de cada faceta SHALL conter os termos da string genérica produzida pelo
engine a partir da STR visual, nos idiomas que `[cobertura]` declara, menos a redução, depois
da seleção das classes de derivação do adaptador, sem filtro por linha do controle
terminológico. Somam-se a eles as formas de número da flexão (`flexao-dos-termos`), na ordem
da string genérica, cada uma logo depois do seu termo. Termo repetido entra uma vez. O campo,
a forma do campo e as aspas SHALL ser os de `[composicao]`.

#### Scenario: Termo novo na STR
- **WHEN** a string genérica de FCT2 ganha `plataforma educacional`, sem exceção, e a fonte
  da Scopus declara FCT2 em pt com plural explícito
- **THEN** o ensaio de `procedimentos gerar scopus` lista, em STR2 e em cada expressão com
  FCT2, `"plataforma educacional"` e `"plataformas educacionais"` a acrescentar

#### Scenario: Variante de padrão
- **WHEN** a string genérica de FCT3 traz `prática educacional` e a base declara a classe
  `padrao`
- **THEN** o bloco de STR3 traz também `prática de ensino`, no mesmo idioma do termo, com a
  origem da variante

#### Scenario: Classe não declarada
- **WHEN** a base não declara a classe `padrao`
- **THEN** o bloco de STR3 não traz as variantes de padrão

#### Scenario: Termo reduzido
- **WHEN** a fonte da ERIC declara `massive open online course` em `[[reducao]]` de FCT2
- **THEN** nenhum bloco da ERIC o contém

#### Scenario: Prefixo por termo e aspas só na locução
- **WHEN** a fonte da ERIC declara FCT3 com campo `abstract`, `forma = "prefixa"` e
  `aspas = "locucao"`
- **THEN** o bloco de STR3 traz `abstract:pedagogy` e `abstract:"teaching strategy"`

#### Scenario: Procedimento gerado sem camadas
- **WHEN** se executa `procedimentos gerar wos`
- **THEN** a tabela de cobertura do procedimento gerado não traz a linha `camadas`

## ADDED Requirements

### Requirement: Ensaio mostra variante do engine e forma do adaptador
O ensaio de `procedimentos gerar` SHALL listar, por base, faceta e idioma, cada variante de
padrão ou singularização acrescentada pelo engine e cada forma de número ou truncamento
acrescentada pelo adaptador, com a origem. Variante não listada MUST NOT entrar no
procedimento.

#### Scenario: Variante listada
- **WHEN** o engine gera `prática de ensino` para `prática educacional`
- **THEN** o ensaio lista a variante e a origem `padrão N+PREP+N`

#### Scenario: Forma de número listada
- **WHEN** o adaptador acrescenta `práticas educacionais` por plural explícito
- **THEN** o ensaio lista a forma e a origem `regra` ou `exceção`

#### Scenario: Sem diferença
- **WHEN** o procedimento gravado é igual ao gerado
- **THEN** o ensaio diz que não há diferença, e nada é gravado
