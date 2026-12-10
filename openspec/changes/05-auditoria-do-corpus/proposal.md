# Proposta

## Why

O que se sabe de uma base fica dividido entre a pasta dela e o registro central das
execuções. As etapas posteriores à identificação não têm vínculo versionado com o Zotero, e o
fluxograma PRISMA não tem origem calculável.

## What Changes

- **BREAKING** O registro das execuções passa à pasta de cada base, em `execucoes.toml`
  (mesmo esquema TOML, sem o nível `bases`); sai `[execucao] registro`.
- `[execucao] mapeamento_zotero`: cada etapa (triagem por título e resumo, texto completo,
  incluídos) ligada a uma coleção ou etiqueta do Zotero.
- `corpus contar`: contagens PRISMA do registro e do mapeamento, com divergências entre
  etapas; `--gravar` grava o instantâneo das chaves por etapa, nunca contagens; `--instantaneo`
  conta sem o Zotero.

## Capabilities

### New Capabilities

- `fluxograma-prisma`: mapeamento das etapas, contagens e instantâneo.

### Modified Capabilities

- `registro-das-execucoes`, `pasta-de-busca-por-base`, `organizacao-por-entidades`; e as que
  citam `[execucao] registro`; `panorama-do-projeto`, que passa a listar os cinco arquivos da
  pasta da base.

## Fora de escopo

- Motivos de exclusão, relatos não obtidos e outros métodos de identificação.
- Regras de triagem e de deduplicação; extração e busca retrospectiva.

## Impact

Depois da 04. A `extracao-e-busca-retrospectiva` perde o mapeamento.
