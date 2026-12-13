## MODIFIED Requirements

### Requirement: Contrato exibido a partir do leitor
`python3 -m rsl projeto mostrar --gramatica` SHALL exibir o contrato completo a partir dessas
declarações. O contrato vem agrupado por documento:
- um grupo por arquivo do protocolo de busca, nomeado pela chave de `[protocolo]`;
- pasta da base, com um grupo por arquivo editável — `adaptador.toml`, `sondagens.toml`
  (roteiro e bloco de resultados) e `estrategia.toml` — e o `execucoes.toml`, escrito só
  pelo fluxo de execução;
- arquivo de sementes;
- arquivo de termos (`[[termos]]`, com os campos da consulta e os do pesquisador, e
  `[[palavras]]`);
- arquivo de mapeamento das etapas do Zotero;
- instantâneo das chaves por etapa.

Para cada elemento, o contrato mostra o que é exigido, o que é opcional e o que reprova. O
grupo de cada arquivo SHALL trazer as suas tabelas e campos, com tipo, exigência e domínio, os
campos de prosa, marcados como tais, e os campos calculados, marcados como tais. O
procedimento gerado e o protocolo legível MUST NOT ter grupo próprio, porque são saída.

O contrato MUST NOT ser mantido à mão num segundo arquivo: documentação que o cite remete
ao subcomando.

#### Scenario: Elemento novo na gramática
- **WHEN** uma change acrescenta à gramática a exigência de um campo
- **THEN** `rsl projeto mostrar --gramatica` passa a exibi-lo, sem edição de outro arquivo

#### Scenario: Conteúdo do contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** a saída traz um grupo para cada uma das oito chaves do protocolo de busca, com a
  tabela de bases e os seus campos exigidos e as formas de identificador, cada um com o seu
  nível de exigência

#### Scenario: Arquivo de sementes no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** a saída traz o grupo do arquivo de sementes, com a tabela `[[sementes]]` e os
  campos `id` e `bases`, cada um com tipo e exigência

#### Scenario: Fonte do procedimento no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** a saída traz o grupo do `adaptador.toml`, com `[[sintaxe]]`, `situacao` e os seus
  valores declaráveis, `sondagem` e a situação e a citação calculadas, `[adaptador]` com o
  estado calculado; o grupo do `sondagens.toml`, com `[[sondagens]]`,
  as leituras e a exigência da leitura inconclusiva; e o grupo do `estrategia.toml`, com os
  campos admitidos de `[prosa]`

#### Scenario: Arquivo de termos no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** a saída traz o grupo do arquivo de termos, com `[[termos]]` e `[[palavras]]`, os
  campos `reducao` e `subconjuntos`, o domínio de `contagem`, a exigência de `origem` e os campos da consulta, e não traz grupo de
  registro de consultas; e não traz grupo do arquivo de exceções de flexão

#### Scenario: Procedimento gerado fora do contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** não há grupo de forma do markdown do procedimento de busca nem do protocolo legível,
  e a saída diz que são gerados por `buscas gerar` e `protocolo gerar`

#### Scenario: Resultado de sondagem no contrato
- **WHEN** se executa `rsl projeto mostrar --gramatica`
- **THEN** o grupo do `sondagens.toml` traz os marcadores do bloco de resultados e
  `[[resultados]]`, com `leitura` do tipo inteiro, a forma do `id` (`sd<n>-<data>`) e
  `selo`, e não traz os campos `resultado` e `estado`, que vêm do roteiro
