## MODIFIED Requirements

### Requirement: Fonte única da gramática
Todo literal de forma que o leitor exige SHALL ser declarado num único lugar do código:

- o esquema de cada arquivo do protocolo de busca: tabelas, campos, tipo, exigência, domínio
  e os campos de prosa;
- o nome de exibição de cada tabela (por exemplo, "Expressões de busca"), usado nas mensagens
  e no protocolo legível;
- forma de identificador (`QERn`, `FCTn`, `STRn`, `EBn`, `CEn`, `BDn`, `SEn`, `Pn`, `In`, `Fn`);
- os nomes dos parâmetros de qualidade que a prosa cita;
- nome dos papéis das expressões (`executada` e `controle`) e a sua forma por extenso;
- os títulos e a ordem das seções do protocolo legível.

Os leitores, o gerador do protocolo legível e as saídas MUST usar essas declarações e MUST NOT
repetir o literal.

#### Scenario: Título repetido no leitor
- **WHEN** se procura, nos módulos de leitura e no gerador, o nome "Strings de busca por
  faceta" como literal
- **THEN** ele aparece só na declaração da gramática

#### Scenario: Título do controle terminológico no contrato
- **WHEN** se executa `rsl gramatica mostrar`
- **THEN** a saída traz o grupo de `[protocolo] controle_terminologico`, com `[[quadros]]`,
  `faceta`, as três linhas (`livre`, `descritores`, `relacionados`) como listas por idioma e a
  tabela dos instrumentos; e não traz a forma `### QTn (FCTn)` nem campo de decisão sobre termo

#### Scenario: Coluna do modo de execução no contrato
- **WHEN** se executa `rsl gramatica mostrar`
- **THEN** o grupo de `[protocolo] expressoes` traz as expressões com `id`, `composicao`,
  `finalidade`, `modo_execucao` e `uso_resultados`, as notas operacionais como prosa opcional e
  os parâmetros de qualidade

### Requirement: Contrato exibido a partir do leitor
`python3 -m rsl gramatica mostrar` SHALL exibir o contrato completo a partir dessas
declarações. O contrato vem agrupado por documento:
- um grupo por arquivo do protocolo de busca, nomeado pela chave de `[protocolo]`;
- pasta da base, com um grupo por arquivo editável: `adaptador.toml`, `sondagens.toml`
  (roteiro e bloco de resultados) e `estrategia.toml`;
- arquivo de sementes;
- arquivo de termos (`[[termos]]` e `[[palavras]]`);
- registro de consultas terminológicas;
- registro das execuções.

Para cada elemento, o contrato mostra o que é exigido, o que é opcional e o que reprova. O
grupo de cada arquivo SHALL trazer as suas tabelas e campos, com tipo, exigência e domínio, os
campos de prosa, marcados como tais, e os campos calculados, marcados como tais. O
procedimento gerado e o protocolo legível MUST NOT ter grupo próprio, porque são saída.

O contrato MUST NOT ser mantido à mão num segundo arquivo: documentação que o cite remete
ao subcomando.

#### Scenario: Elemento novo na gramática
- **WHEN** uma change acrescenta à gramática a exigência de um campo
- **THEN** `rsl gramatica mostrar` passa a exibi-lo, sem edição de outro arquivo

#### Scenario: Conteúdo do contrato
- **WHEN** se executa `rsl gramatica mostrar`
- **THEN** a saída traz um grupo para cada uma das oito chaves do protocolo de busca, com a
  tabela de bases e os seus campos exigidos e as formas de identificador, cada um com o seu
  nível de exigência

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
- **THEN** não há grupo de forma do markdown do procedimento de busca nem do protocolo legível,
  e a saída diz que são gerados por `base gerar` e `protocolo gerar`

#### Scenario: Resultado de sondagem no contrato
- **WHEN** se executa `rsl gramatica mostrar`
- **THEN** o grupo do `sondagens.toml` traz os marcadores do bloco de resultados e
  `[[resultados]]`, com `leitura` do tipo inteiro, a forma do `id` (`sd<n>-<data>`) e
  `selo`, e não traz os campos `resultado` e `estado`, que vêm do roteiro
