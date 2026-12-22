# Proposta

## Why

Specs, código, autoteste e skills citam ids concretos. Mudada a numeração, ficam
errados sem reprovação. Dois prefixos colidem: `P` serve ao
procedimento e ao degrau de precisão, e `R` serve ao degrau de revocação e ao retorno de
consulta da sondagem.

## What Changes

- **BREAKING:** procedimento `Pn` → `PRDn`; sondagem `SDn` → `SNDn`, com as citações `sdn` →
  `sndn`; retorno de consulta `R<k>` → `RET<k>`. Os degraus `P` e `R` ficam. Protocolo,
  sondagens e adaptadores migrados; procedimentos regenerados.
- Os prefixos de execução e de retorno entram na gramática. Código e fixtures compõem os ids a
  partir dos prefixos.
- A guarda do autoteste reprova id concreto em código, autoteste, skills, specs, deltas e
  `config.toml`.
- Cenários usam o papel do componente; ajudas e mensagens usam a forma (`FCTn`).

## Capabilities

### New Capabilities

### Modified Capabilities
- `gramatica-do-protocolo`: formas renomeadas e novas; nenhum id concreto em componente.

## Impact

- `src/rsl`, 24 specs, 9 skills e `config.toml`.
- Dados: `docs/protocolo`, e `sondagens`, `adaptador` e `estrategia` das bases.
- O registro das execuções é migrado pelo pesquisador.

Fora de escopo:
- nomes de base;
- histórico arquivado;
- `STRX`;
- notas no Zotero.
