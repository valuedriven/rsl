# Proposta

## Why

Specs, código e autoteste recusam nomes, chaves e campos retirados com mensagem própria. O
pesquisador decidiu, em 2026-12-11, que vale o estado atual: o histórico fica no git.

## What Changes

- **BREAKING** Sem recusa específica de comando, opção, chave, parâmetro, campo ou rótulo
  retirado: o item reprova como desconhecido (USO, CONFIGURACAO ou DADOS).
- Saem a tabela de chaves retiradas, as listas de campos retirados e os casos de autoteste
  delas; a conferência de caminho literal cobre só chaves vigentes.
- Execução do registro com esquema fechado.
- Requisitos deixam de citar changes passadas.

## Fora de escopo

- `termos migrar` e leituras de formato anterior.
- "Saídas preservadas" de `derivacao-das-expressoes`.
- `openspec/changes/archive/` (edição direta).

## Capabilities

### New Capabilities

### Modified Capabilities

- `interface-de-comando`, `organizacao-por-entidades`, `catalogo-de-apoio`,
  `arquivos-do-protocolo`, `acesso-ao-zotero`, `analise-da-sensibilidade`,
  `cobertura-por-base`, `derivacao-das-expressoes`, `fonte-do-procedimento`,
  `leitura-do-protocolo`, `gramatica-do-protocolo`, `relatorio-de-indicadores`,
  `sondagens-por-base`, `registro-das-execucoes`, `validacao-terminologica`: sem item
  retirado.

## Impact

Depois da 06 arquivada; independente de 07, 08 e 09. Atinge configuração, coerência, registro das execuções,
esquemas, `--evidencia`, registro de consultas dos termos e autoteste.
