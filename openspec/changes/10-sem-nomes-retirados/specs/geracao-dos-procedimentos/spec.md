## ADDED Requirements

### Requirement: Composição dos blocos de string por faceta
O bloco de string de cada faceta SHALL conter os termos da string genérica produzida pelo
engine a partir da STR visual, nos idiomas que `[cobertura]` declara, menos a redução, depois
da seleção das classes de derivação do adaptador, sem filtro por linha do controle
terminológico. Somam-se a eles as formas de número da flexão (`flexao-dos-termos`), na ordem
da string genérica, cada uma logo depois do seu termo. Termo repetido entra uma vez. O campo,
a forma do campo e as aspas SHALL ser os de `[composicao]`.

#### Scenario: Termo novo na STR
- **WHEN** a string genérica de FCT2 ganha `plataforma educacional`, sem exceção, e a fonte
  da Scopus declara FCT2 em pt com plural explícito
- **THEN** o ensaio de `buscas gerar --base scopus` lista, em STR2 e em cada expressão com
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

## REMOVED Requirements

### Requirement: Composição dos blocos a partir da STR
**Reason**: o requisito tem cenário que cita item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Composição dos blocos de string por faceta», com o texto vigente e sem esse cenário.
