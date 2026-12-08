## MODIFIED Requirements

### Requirement: Fonte única da gramática
Todo literal de forma que o leitor exige SHALL ser declarado num único lugar do código:

- título de seção e o seu nível;
- cabeçalho e colunas exigidas de cada tabela;
- rótulo de linha (por exemplo, as linhas do quadro terminológico);
- marcador de lista (por exemplo, `- QGR:` e `- Execução:`);
- forma de identificador (`QERn`, `FCTn`, `QTn`, `STRn`, `EBn`, `CEn`, `BDn`, `SEn`);
- frase-padrão de onde se lê um parâmetro (por exemplo, "recuperação inferior a N%");
- nome dos papéis das expressões (`executada` e `controle`) e a sua forma por extenso.

Os leitores e as saídas MUST usar essas declarações e MUST NOT repetir o literal.

#### Scenario: Título repetido no leitor
- **WHEN** se procura, nos módulos de leitura, o título "Strings de busca por faceta" como
  literal
- **THEN** ele aparece só na declaração da gramática

#### Scenario: Título do controle terminológico no contrato
- **WHEN** se executa `rsl gramatica mostrar`
- **THEN** a saída traz a seção "Controle terminológico", a forma `### QTn (FCTn)`, o
  cabeçalho `| Termo | <idioma> | … |` e os três rótulos de linha do quadro, cada um com o
  nome interno, e não traz o campo `camadas` da cobertura nem a forma `CTn`

#### Scenario: Coluna do modo de execução no contrato
- **WHEN** se executa `rsl gramatica mostrar`
- **THEN** o cabeçalho exigido da tabela "Expressões de busca" é `ID`, `Expressão`,
  `Finalidade`, `Modo de execução` e `Uso dos resultados`

### Requirement: Contrato do guia de procedimentos na gramática
`gramatica mostrar` SHALL exibir, num grupo próprio, o contrato de forma do guia de
procedimentos que o catálogo lê: título de módulo, de etapa e de passo, os rótulos dos
subitens, o item aninhado sob rótulo, a marca de adaptação e os marcadores do bloco gerado.
O guia MUST NOT repetir esse contrato em prosa: remete ao subcomando.

#### Scenario: Grupo do guia
- **WHEN** se executa `rsl gramatica mostrar`
- **THEN** a saída traz o grupo do guia, com `## M<n> — `, `### E<n> — `, os rótulos
  `Documento`, `Documentos`, `Script`, `Scripts`, `Skill`, `Skills`, `Apoio` e `Ordem`, o
  item aninhado `    - <item>` e os dois marcadores do bloco gerado, e não traz os rótulos
  `Fonte` e `Fontes`

#### Scenario: Rótulo novo no leitor
- **WHEN** uma change acrescenta um rótulo de subitem ao leitor do guia
- **THEN** `rsl gramatica mostrar` passa a exibi-lo, sem edição do guia
