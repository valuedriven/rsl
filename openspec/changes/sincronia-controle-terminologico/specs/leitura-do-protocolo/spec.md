## ADDED Requirements

### Requirement: Orientação ao fim de cada bloco da conferência
A saída de `documentos validar` SHALL terminar cada bloco (RELATOS e PROBLEMAS) com uma
orientação de procedimento. Para cada tipo de achado presente no bloco, a orientação SHALL
dizer o arquivo a ajustar e o comando a executar em seguida, uma vez por tipo e não por
ocorrência, na ordem em que os tipos aparecem no bloco. O achado que não tem ação, por ser só
medida, MUST NOT ganhar orientação. Bloco sem achado não traz orientação. A orientação MUST
NOT alterar o código de saída.

Ao menos estes tipos SHALL ter orientação:
- divergência de classificação: a linha no quadro do protocolo ou a decisão no registro, e
  `termos validar --gravar`;
- exceção de flexão órfã: retirar a entrada de `[dados] flexoes` ou devolver o termo a uma
  STR ou lista de base;
- termo da STR fora da lista escrita à mão de uma base: `buscas/<sigla>/estrategia.toml`
  (incluir na lista ou declarar em `[[reducao]]`), e `busca gerar <sigla> --gravar`;
- procedimento diferente da geração: a fonte da base e `busca gerar <sigla> --gravar`.

#### Scenario: Orientação de órfãs
- **WHEN** o bloco RELATOS traz três exceções de flexão órfãs
- **THEN** o bloco termina com uma só orientação para elas, que nomeia `[dados] flexoes`

#### Scenario: Orientação de termo fora da lista
- **WHEN** o bloco PROBLEMAS traz `eric: FCT2: 'language instruction' …`
- **THEN** o bloco termina com a orientação que nomeia `buscas/eric/estrategia.toml`, as duas
  saídas e `busca gerar eric --gravar`

#### Scenario: Medida sem orientação
- **WHEN** o bloco RELATOS traz só a cobertura por faceta e a contagem por idioma
- **THEN** o bloco não traz orientação

### Requirement: Autoteste prova a orientação
O autoteste SHALL provar que todo tipo de achado com ação listado em "Orientação ao fim de
cada bloco da conferência" produz a sua orientação. O autoteste SHALL falhar se um tipo novo
de achado com ação surgir sem orientação.

#### Scenario: Tipo sem orientação
- **WHEN** o autoteste declara um tipo de achado com ação sem entrada de orientação
- **THEN** o autoteste falha, nomeando o tipo
