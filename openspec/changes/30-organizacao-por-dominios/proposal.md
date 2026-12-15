## Why

Os pacotes de `src/rsl` se dividem por camada técnica e espalham conceitos: a semente está em
~15 arquivos; a pasta da base, em quatro módulos com ciclos. O M3/E3 em diante ainda não tem código; o lugar de cada coisa precisa estar fixado antes.

## What Changes

- Mapa de domínios num ponto único, com a dependência permitida de cada um, inclusive sem código.
- Autoteste reprova import fora do mapa, import de submódulo de outro domínio, ciclo no mapa e
  módulo fora de domínio; substitui as conferências de direção atuais.
- `projeto mostrar --dominios` exibe o mapa.
- `src/rsl` migra para os domínios; `dominio/` se dissolve.
- Specs agrupadas em `openspec/specs/<domínio>/`.

Decisão do pesquisador: substitui a reorganização por camada de 2026-12-08.

Fora de escopo: unificar a normalização do DOI (muda identificadores de execução), modelar
registro e estudo como entidades distintas no comportamento, renomear comandos, dividir os
arquivos do autoteste, criar pasta de domínio sem código.

## Capabilities

### New Capabilities
- `suporte/organizacao-por-dominios`: mapa de domínios e regra de dependência do código.

### Modified Capabilities

## Impact

Todo `src/rsl` (imports e `tabela_de_comandos`), autoteste, `openspec/specs`, `README.md` §Mapa.
Aplicar depois do arquivamento das changes 28 e 29.
