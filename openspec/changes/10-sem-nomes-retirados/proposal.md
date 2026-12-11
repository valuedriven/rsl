# Proposta

## Why

Specs e código guardam recusas, migração e leituras de itens e formatos retirados. Decisão
do pesquisador (2026-12-11): vale o estado atual; o histórico fica no git.

## What Changes

- **BREAKING** Item retirado reprova como desconhecido, sem recusa própria; saem a tabela
  de chaves retiradas e as listas de campos retirados.
- Execução do registro com esquema fechado.
- **BREAKING** Saem `termos migrar` e as leituras de formato anterior.
- Saem "Saídas preservadas" e as citações de changes passadas.

## Fora de escopo

- Mudar regra vigente: só sai o que trata de item, formato ou estado anterior.

## Capabilities

### New Capabilities

### Modified Capabilities

- `interface-de-comando`, `organizacao-por-entidades`, `catalogo-de-apoio`, `gestao-dos-termos`,
  `arquivos-do-protocolo`, `acesso-ao-zotero`, `analise-da-sensibilidade`,
  `cobertura-por-base`, `derivacao-das-expressoes`, `fonte-do-procedimento`,
  `leitura-do-protocolo`, `gramatica-do-protocolo`, `relatorio-de-indicadores`,
  `sondagens-por-base`, `registro-das-execucoes`, `validacao-terminologica`,
  `geracao-dos-procedimentos`: sem item
  retirado.

## Impact

Depois da 06 arquivada; independente de 07, 08 e 09. Atinge configuração, coerência,
registros, esquemas, termos e autoteste.
