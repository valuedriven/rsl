# Spec Delta

## MODIFIED Requirements

### Requirement: Contrato exibido a partir do leitor
`python3 -m rsl documentos gramatica` SHALL exibir o contrato completo a partir dessas
declarações. O contrato vem agrupado por documento:
- protocolo;
- fonte do procedimento de busca;
- arquivo de sementes;
- arquivo de exceções de flexão;
- resultado de sondagem no registro de execução;
- arquivo de avaliação (`docs/avaliacao.toml`).

Para cada elemento, o contrato mostra o que é exigido, o que é opcional e o que reprova. O
grupo da fonte do procedimento SHALL trazer as tabelas e campos de `procedimento.toml`, com
tipo, exigência e domínio, e os fragmentos admitidos, com a forma exigida de cada um. O
procedimento gerado MUST NOT ter grupo próprio, porque é saída.

O contrato MUST NOT ser mantido à mão num segundo arquivo: documentação que o cite remete
ao subcomando.

#### Scenario: Elemento novo na gramática
- **WHEN** uma change acrescenta à gramática a exigência de uma coluna
- **THEN** `rsl documentos gramatica` passa a exibi-la, sem edição de outro arquivo

#### Scenario: Conteúdo do contrato
- **WHEN** se executa `rsl documentos gramatica`
- **THEN** a saída lista, entre outros, a seção "Conjunto-semente", as colunas exigidas da
  tabela de bases e as formas de identificador, cada uma com o seu nível de exigência

#### Scenario: Arquivo de sementes no contrato
- **WHEN** se executa `rsl documentos gramatica`
- **THEN** a saída traz o grupo do arquivo de sementes, com a tabela `[[sementes]]` e os
  campos `id` e `bases`, cada um com tipo e exigência

#### Scenario: Fonte do procedimento no contrato
- **WHEN** se executa `rsl documentos gramatica`
- **THEN** a saída traz o grupo da fonte do procedimento. Nele estão `[[sintaxe]]`, com
  `situacao` e os seus cinco valores, `[[sondagens]]`, com as leituras e a exigência da
  leitura inconclusiva, e a lista dos fragmentos admitidos

#### Scenario: Procedimento gerado fora do contrato
- **WHEN** se executa `rsl documentos gramatica`
- **THEN** não há grupo de forma do markdown do procedimento de busca, e a saída diz que ele
  é gerado por `procedimentos gerar`

#### Scenario: Arquivo de avaliação no contrato
- **WHEN** se executa `rsl documentos gramatica`
- **THEN** a saída traz o grupo do arquivo de avaliação, com as tabelas `[[componentes]]`,
  `[[arestas]]`, `[[secoes]]` e `[[secoes.criterios]]`, cada campo com tipo e exigência

## ADDED Requirements

### Requirement: Esquema do arquivo de avaliação na gramática
A gramática SHALL declarar o esquema de `docs/avaliacao.toml`: `versao`, `[faixas]`,
`[[componentes]]`, `[[arestas]]`, `[[secoes]]` e `[[secoes.criterios]]`, com campo, tipo e
exigência. O leitor MUST usar essa declaração, e o autoteste MUST gerar os casos de campo
ausente e desconhecido.

#### Scenario: Grupo no contrato
- **WHEN** se executa `rsl documentos gramatica`
- **THEN** o grupo do arquivo de avaliação mostra as tabelas e os campos com tipo e exigência

#### Scenario: Campo ausente
- **WHEN** `versao` não consta do arquivo
- **THEN** a leitura termina com PROTOCOLO_ILEGIVEL, nomeando o campo

#### Scenario: Campo desconhecido
- **WHEN** uma tabela do arquivo traz o campo `foo`
- **THEN** a leitura termina com PROTOCOLO_ILEGIVEL, nomeando o campo

#### Scenario: Autoteste do esquema
- **WHEN** o esquema ganha um campo obrigatório
- **THEN** o autoteste passa a gerar o caso de campo ausente para ele
