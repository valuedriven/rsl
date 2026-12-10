# Proposta

## Why

Os 26 grupos de comando são componentes técnicos (`recuperacao`, `registros`, `dados`), não
as entidades da revisão; 16 têm um verbo só. Opções homônimas têm contratos diferentes
(`--retorno`, `--exportacao`, `--lote`, `--data-hora`), e há comando que grava sem `--gravar`.

## What Changes

- **BREAKING** Forma `<componente> <verbo> [opções]`: componente é nó da hierarquia
  revisão → entidade → componente (`termos`, `buscas`, `corpus`…); verbo no infinitivo, de
  lista fechada; base e atributo (`--recuperacao`) viram opção. Nomes antigos saem com USO.
- **BREAKING** Uma regra por opção: mesmo nome, mesma aridade e significado; `--gravar` é a
  única via de escrita; `--rebaixar` substitui `--force`; `--json` em todo `mostrar` e
  `validar`.
- A tabela de comandos sai do ponto de entrada; o catálogo a lê sem importá-lo.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `interface-de-comando`: forma, listas fechadas, regra das opções e nomes retirados.
- Specs que citam comandos: deltas só de citação, geradas após a revisão do mapeamento.

## Fora de escopo

- Comportamento de cada comando além de nome, opções e exigência de `--gravar`.
- Nomes de skills e de arquivos; `extracao` e `analises` (sem comandos ainda).

## Impact

Depois da 05. Parser, autoteste, catálogo, skills, guia, README.
