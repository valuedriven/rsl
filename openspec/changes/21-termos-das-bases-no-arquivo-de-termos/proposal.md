# Proposal

## Why

Hoje a decisão sobre os termos de cada base fica espalhada pela pasta da base: formas fora do
quadro em `[[formas_da_base]]` (`adaptador.toml`) e listas escritas à mão em `[[radical]]`,
`[[subconjuntos]]` e `[[reducao]]` (`estrategia.toml`). Uma edição do quadro deixa essas listas
defasadas (`learning` no ERIC), e as exceções permitem termos de string fora do controle
terminológico. O controle de termos deve ser um só, centralizado no arquivo de termos.

## What Changes

- **BREAKING** Sai `[[formas_da_base]]`: todo termo de string de base é termo do quadro.
- **BREAKING** A forma radical é derivada: os termos da STR da faceta que nenhum outro termo
  dela alcança, menos os reduzidos. `[[radical]]` perde `termos`.
- **BREAKING** A redução e o subconjunto se declaram na tabela do termo no arquivo de termos
  (`reducao`, `subconjuntos`, por base); `[[reducao]]` sai, e `[[subconjuntos]]` perde
  `termos`.
- Termo que sai do quadro leva consigo a sua escolha por base.
- Migração única das listas das quatro bases.

Fora de escopo: consultas escritas à mão em `[[variantes]]` e `[[curadas]]` (questão aberta
no design); o selo do quadro (change 20). Depende da change 19.

## Capabilities

### New Capabilities

### Modified Capabilities
- `gestao-dos-termos`: escolha do termo por base no arquivo de termos; forma radical
  derivada; saem as formas da base.

## Impact

`src/rsl/sincronia.py`, `adaptadores/esquema.py`, `pasta.py`, `composicao.py`,
`derivado.py`, `procedimento.py`, `dominio/termos.py`, autoteste, `estrategia.toml` e
`adaptador.toml` das bases, `docs/protocolo/termos.toml`, README e skills `adaptar-base` e
`estabelecer-controle-terminologico`.
