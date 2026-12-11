# Proposta

## Why

O histórico de decisões e o registro manual de pendências são mantidos à mão, em paralelo
ao git. O pesquisador decidiu, em 2026-12-10, que o histórico do git assume o registro e que
o registro manual de pendências sai.

## What Changes

- **BREAKING** Saem `[gestao] decisoes` e `[gestao] pendencias` e os seus arquivos; a chave
  presente reprova com CONFIGURACAO, como qualquer chave fora do esquema.
- `projeto mostrar` deixa de exibir pendências registradas (`PDnn`).
- Decisão e emenda se registram na mensagem do commit; skills e documentos deixam de citar
  os dois arquivos.

## Fora de escopo

- `pendencias mostrar` e as pendências calculadas dos dados.
- Mover as pastas das entidades para `docs/` (edição direta, depois da 06).
- Migrar entradas do histórico ou pendências abertas.

## Capabilities

### New Capabilities

### Modified Capabilities

- `organizacao-por-entidades`: `[gestao]` sem `decisoes` e `pendencias`; as duas reprovam.
- `panorama-do-projeto`: sem pendências registradas.
- `avaliacao-do-projeto`: backlog sem arquivo de pendências.
- `cascata-dos-artefatos`: impacto declarado no commit, não no histórico.
- `leitura-do-protocolo`: versões do protocolo no git.

## Impact

Depois da 06 arquivada. Atinge configuração, panorama, autoteste, skills (`registrar-decisao`,
`revisar-projeto` e as que citam `PDnn`), README, `OPENCODE.md` e documentos da gestão e do
protocolo.
