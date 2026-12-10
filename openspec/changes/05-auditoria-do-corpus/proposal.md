# Proposta

## Why

O que se sabe de uma base fica dividido entre a pasta dela e o registro central das
execuções. As etapas posteriores à identificação (deduplicação, triagens, incluídos) não têm
vínculo versionado com as coleções e etiquetas do Zotero, e o fluxograma PRISMA não tem
origem calculável.

## What Changes

- **BREAKING** O registro da coleta passa para a pasta de cada base, como arquivo de nome fixo
  (TOML), e sai `[execucao] registro`.
- `[execucao] mapeamento_zotero`: cada etapa do fluxo ligada à coleção ou etiqueta que a
  materializa.
- Comando que calcula as contagens PRISMA a partir do mapeamento; com `--gravar`, grava o
  instantâneo das chaves por etapa, nunca contagens (AGENTS.md §7).

## Decisões pendentes do pesquisador

- Formato do registro: TOML (decidido em `registro-das-execucoes-em-toml`) ou o
  `registro_coleta.md` da estrutura-alvo.
- Se o mapeamento sai de `extracao-e-busca-retrospectiva` para esta change.

## Fora de escopo

- Extração e busca retrospectiva.
- Regras de triagem e de deduplicação.
