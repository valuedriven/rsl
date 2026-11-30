# Spec Delta

## ADDED Requirements

### Requirement: Esquema do arquivo de avaliação na gramática
A gramática SHALL declarar, num grupo próprio de `documentos gramatica`, o esquema do arquivo
de avaliação: `versao`, `[faixas]`,
`[[componentes]]`, `[[arestas]]`, `[[secoes]]` e `[[secoes.criterios]]`, com campo, tipo e
exigência. O componente MUST declarar `fonte` (`protocolo`, `codigo` ou `artefato`); a aresta
MUST declarar `de`, `para`, `tipo`, `verificacao` e `acao`. O leitor MUST usar essa declaração,
e o autoteste MUST gerar os casos de campo ausente e desconhecido.

#### Scenario: Grupo no contrato
- **WHEN** se executa `rsl documentos gramatica`
- **THEN** a saída traz o grupo do arquivo de avaliação, com as tabelas `[[componentes]]`,
  `[[arestas]]`, `[[secoes]]` e `[[secoes.criterios]]`, cada campo com tipo e exigência,
  inclusive `fonte` do componente

#### Scenario: Componente de código
- **WHEN** o arquivo declara um componente com `fonte = "codigo"`
- **THEN** a gramática aceita o campo e o leitor exige o caminho do módulo

#### Scenario: Campo ausente
- **WHEN** `versao` não consta do arquivo
- **THEN** a leitura termina com PROTOCOLO_ILEGIVEL, nomeando o campo

#### Scenario: Campo desconhecido
- **WHEN** uma tabela do arquivo traz o campo `foo`
- **THEN** a leitura termina com PROTOCOLO_ILEGIVEL, nomeando o campo

#### Scenario: Autoteste do esquema
- **WHEN** o esquema ganha um campo obrigatório
- **THEN** o autoteste passa a gerar o caso de campo ausente para ele
