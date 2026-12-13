## MODIFIED Requirements

### Requirement: Orientação ao fim de cada bloco da conferência
A saída de `protocolo validar` SHALL terminar cada bloco (RELATOS e PROBLEMAS) com uma
orientação de procedimento. Para cada tipo de achado presente no bloco, a orientação SHALL
dizer o arquivo a ajustar e o comando a executar em seguida, uma vez por tipo e não por
ocorrência, na ordem em que os tipos aparecem no bloco. O achado que não tem ação, por ser só
medida, MUST NOT ganhar orientação. Bloco sem achado não traz orientação. A orientação MUST
NOT alterar o código de saída.

Ao menos estes tipos SHALL ter orientação:
- divergência de classificação: a linha no quadro do protocolo ou a decisão no registro, e
  `termos validar --gravar`;
- exceção de flexão órfã: retirar a entrada de `[protocolo] termos` ou devolver o termo a uma
  STR ou lista de base;
- termo da STR fora das strings de uma base: a tabela do termo no arquivo de termos
  (`[protocolo] termos`), com as duas saídas, incluir a base e a seleção em `subconjuntos` ou
  declarar a base em `reducao`, e `buscas gerar --base <sigla> --gravar`;
- procedimento diferente da geração: a fonte da base e `buscas gerar --base <sigla> --gravar`.

#### Scenario: Orientação de órfãs
- **WHEN** o bloco RELATOS traz três exceções de flexão órfãs
- **THEN** o bloco termina com uma só orientação para elas, que nomeia `[protocolo] termos`

#### Scenario: Orientação de termo fora da lista
- **WHEN** o bloco PROBLEMAS traz `eric: FCT2: 'language instruction' …`
- **THEN** o bloco termina com a orientação que nomeia a tabela do termo em `[protocolo] termos`,
  as duas saídas (`subconjuntos` e `reducao`) e `buscas gerar --base eric --gravar`

#### Scenario: Medida sem orientação
- **WHEN** o bloco RELATOS traz só a cobertura por faceta e a contagem por idioma
- **THEN** o bloco não traz orientação
