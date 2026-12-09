# Proposta

## Why

A estrutura por entidade prevê `extracao/` e `snowballing/` em `[execucao]`, mas ainda não há
conteúdo: o formulário de extração (I2) tem os grupos G1–G7 a definir e a busca retrospectiva
(P11) não foi executada. Como a pasta da entidade é fechada, a chave não pode nascer antes do
arquivo. Esta change registra o trabalho para que ele entre junto com a atividade.

## What Changes

- Chave `[execucao] extracao`: fichas dos estudos incluídos, ligadas ao item do Zotero pela
  chave do item, com o esquema derivado do formulário I2.
- Chave `[execucao] snowballing`: registro da busca retrospectiva (P11), com uma geração, só
  sobre os incluídos: estudo de origem, referência, data e decisão.
- Chave `[execucao] mapeamento_zotero` (`auditoria_corpus/`): rastreabilidade entre o
  repositório e o Zotero, ligando cada etapa do fluxo (identificação, deduplicação, triagem
  por título e resumo, texto completo, incluídos) à coleção ou à etiqueta que a materializa.
  Nasce com a primeira etapa posterior à identificação.
- Esquemas na gramática e conferência por `dados validar`.

## Capabilities

### New Capabilities

- `extracao-dos-estudos`, `busca-retrospectiva`: a definir quando a atividade começar.

### Modified Capabilities

- `organizacao-por-entidades`: as duas chaves novas.

## Fora de escopo

- Definir os grupos G1–G7 do formulário: é decisão do pesquisador (M3/E4).
- `snapshots_prisma.toml`: adiado.
- Decomposição do protocolo: change própria.

## Impact

Depende da decomposição do protocolo (o formulário I2 passa a `instrumentos_ferramentas.toml`).
Specs, design e tarefas ficam para quando a atividade começar.
