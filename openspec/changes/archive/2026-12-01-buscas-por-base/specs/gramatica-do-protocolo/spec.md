# Spec Delta

## MODIFIED Requirements

### Requirement: Contrato exibido a partir do leitor
`python3 -m rsl documentos gramatica` SHALL exibir o contrato completo a partir dessas
declarações. O contrato vem agrupado por documento:
- protocolo;
- pasta da base, com um grupo por arquivo editável: `adaptador.toml`, `sondagens.toml`
  (roteiro e bloco de resultados) e `estrategia.toml`;
- arquivo de sementes;
- arquivo de exceções de flexão.

Para cada elemento, o contrato mostra o que é exigido, o que é opcional e o que reprova. O
grupo de cada arquivo da pasta SHALL trazer as suas tabelas e campos, com tipo, exigência e
domínio, os campos admitidos de `[prosa]`, com a forma exigida de cada um, e os campos
calculados, marcados como tais. O procedimento gerado MUST NOT ter grupo próprio, porque é
saída.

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
- **THEN** a saída traz o grupo do `adaptador.toml`, com `[[sintaxe]]`, `situacao` e os seus
  valores declaráveis, `sondagem` e a situação e a citação calculadas, e `[adaptador]` com o
  estado calculado; o grupo do `sondagens.toml`, com `[[sondagens]]`, as leituras e a
  exigência da leitura inconclusiva; e o grupo do `estrategia.toml`, com os campos admitidos
  de `[prosa]`

#### Scenario: Procedimento gerado fora do contrato
- **WHEN** se executa `rsl documentos gramatica`
- **THEN** não há grupo de forma do markdown do procedimento de busca, e a saída diz que ele
  é gerado por `procedimentos gerar`

#### Scenario: Resultado de sondagem no contrato
- **WHEN** se executa `rsl documentos gramatica`
- **THEN** o grupo do `sondagens.toml` traz os marcadores do bloco de resultados e
  `[[resultados]]`, com `leitura` do tipo inteiro, a forma do `id` (`sd<n>-<data>`) e
  `selo`, e não traz os campos `resultado` e `estado`, que vêm do roteiro
