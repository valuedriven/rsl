## MODIFIED Requirements

### Requirement: Contrato exibido a partir do leitor
`python3 -m rsl gramatica mostrar` SHALL exibir o contrato completo a partir dessas
declarações. O contrato vem agrupado por documento:
- protocolo;
- pasta da base, com um grupo por arquivo editável: `adaptador.toml`, `sondagens.toml`
  (roteiro e bloco de resultados) e `estrategia.toml`;
- arquivo de sementes;
- arquivo de termos (`[[termos]]` e `[[palavras]]`);
- registro de consultas terminológicas.

Para cada elemento, o contrato mostra o que é exigido, o que é opcional e o que reprova. O
grupo de cada arquivo da pasta SHALL trazer as suas tabelas e campos, com tipo, exigência e
domínio, os campos admitidos de `[prosa]`, com a forma exigida de cada um, e os campos
calculados, marcados como tais. O procedimento gerado MUST NOT ter grupo próprio, porque é
saída.

O contrato MUST NOT ser mantido à mão num segundo arquivo: documentação que o cite remete
ao subcomando.

#### Scenario: Elemento novo na gramática
- **WHEN** uma change acrescenta à gramática a exigência de uma coluna
- **THEN** `rsl gramatica mostrar` passa a exibi-la, sem edição de outro arquivo

#### Scenario: Conteúdo do contrato
- **WHEN** se executa `rsl gramatica mostrar`
- **THEN** a saída lista, entre outros, a seção "Conjunto-semente", as colunas exigidas da
  tabela de bases e as formas de identificador, cada uma com o seu nível de exigência

#### Scenario: Arquivo de sementes no contrato
- **WHEN** se executa `rsl gramatica mostrar`
- **THEN** a saída traz o grupo do arquivo de sementes, com a tabela `[[sementes]]` e os
  campos `id` e `bases`, cada um com tipo e exigência

#### Scenario: Fonte do procedimento no contrato
- **WHEN** se executa `rsl gramatica mostrar`
- **THEN** a saída traz o grupo do `adaptador.toml`, com `[[sintaxe]]`, `situacao` e os seus
  valores declaráveis, `sondagem` e a situação e a citação calculadas, `[adaptador]` com o
  estado calculado e `[[formas_da_base]]`; o grupo do `sondagens.toml`, com `[[sondagens]]`,
  as leituras e a exigência da leitura inconclusiva; e o grupo do `estrategia.toml`, com os
  campos admitidos de `[prosa]`

#### Scenario: Arquivo de termos no contrato
- **WHEN** se executa `rsl gramatica mostrar`
- **THEN** a saída traz o grupo do arquivo de termos, com `[[termos]]` e `[[palavras]]`, o
  domínio de `contagem` e a exigência de `origem`, e o grupo do registro de consultas, só com
  os campos do script; e não traz grupo do arquivo de exceções de flexão

#### Scenario: Procedimento gerado fora do contrato
- **WHEN** se executa `rsl gramatica mostrar`
- **THEN** não há grupo de forma do markdown do procedimento de busca, e a saída diz que ele
  é gerado por `base gerar`

#### Scenario: Resultado de sondagem no contrato
- **WHEN** se executa `rsl gramatica mostrar`
- **THEN** o grupo do `sondagens.toml` traz os marcadores do bloco de resultados e
  `[[resultados]]`, com `leitura` do tipo inteiro, a forma do `id` (`sd<n>-<data>`) e
  `selo`, e não traz os campos `resultado` e `estado`, que vêm do roteiro

### Requirement: Esquema da fonte do procedimento na gramática
A gramática SHALL declarar a forma da fonte do procedimento (esquema do arquivo da fonte,
campos admitidos de `[prosa]` e categorias mínimas), o esqueleto e o texto fixo do procedimento
gerado, o esquema do arquivo de termos, o do registro de consultas e o do resultado de
sondagem no arquivo de sondagens. O leitor e o gerador MUST usar essas declarações, sem
repetir o literal. O autoteste MUST gerar delas os casos de campo ausente, campo desconhecido
e valor fora do domínio.

#### Scenario: Campo novo na fonte
- **WHEN** uma change acrescenta um campo obrigatório a `[[sondagens]]`
- **THEN** `rsl gramatica mostrar` o exibe, e o autoteste passa a gerar o caso de campo
  ausente

#### Scenario: Campo novo no resultado de sondagem
- **WHEN** uma change acrescenta um campo obrigatório ao resultado de sondagem
- **THEN** `rsl gramatica mostrar` o exibe no grupo do arquivo de sondagens, e o
  autoteste passa a gerar o caso de campo ausente desse arquivo

#### Scenario: Campo novo no arquivo de termos
- **WHEN** uma change acrescenta um campo a `[[termos]]`
- **THEN** `rsl gramatica mostrar` o exibe, e o autoteste passa a gerar o caso de valor fora
  do domínio

### Requirement: Esquema do arquivo de sementes na gramática
A gramática SHALL declarar o esquema do arquivo de sementes: o nome da tabela e, para cada
campo, o nome, o tipo e a exigência. O leitor MUST usar essa declaração para aceitar ou
reprovar o arquivo, e o autoteste MUST gerar a partir dela os casos de campo ausente e de
campo desconhecido. Os campos declarados SHALL ser os do esquema estruturado: `id`,
`autores`, `ano`, `titulo`, `veiculo`, `volume`, `numero`, `paginas`, `doi`, `bases`,
`facetas`, `verificacao`, `nota` e `veiculo_conferido`.

#### Scenario: Campo novo no esquema
- **WHEN** uma change acrescenta um campo obrigatório ao esquema
- **THEN** `rsl gramatica mostrar` o exibe, e o autoteste passa a gerar o caso de campo ausente

#### Scenario: Caminho fora da gramática
- **WHEN** se procura nas declarações da gramática o caminho configurado em `[protocolo] sementes`
- **THEN** não há ocorrência, porque o caminho vem do `config.toml`

#### Scenario: Esquema estruturado exibido
- **WHEN** se executa `rsl gramatica mostrar`
- **THEN** o grupo do arquivo de sementes traz os 14 campos do esquema estruturado, cada
  um com tipo e exigência, o `id` com a exigência de sequência a partir de SE1, e não
  traz `semente`
