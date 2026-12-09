# Proposta

## Why

Quatro skills de terceiros foram instaladas em `.agents/skills/` e registradas em
`skills-lock.json` (`codebase-design`, `domain-modeling`, `grilling`,
`improve-codebase-architecture`). São ferramentas de desenvolvimento, não apoio a passo da
revisão, e não entram no catálogo; mesmo assim, a conferência do catálogo as acusa como órfãs
e reprova o guia.

## What Changes

- Skill cuja pasta tem entrada em `skills-lock.json` fica fora do catálogo: não é órfã, não
  aparece na tabela de skills nem no `--json`, e passo que a cite reprova, nomeando a skill
  como de terceiros.
- O critério é o próprio `skills-lock.json`, mantido pelo instalador; não há lista no projeto.
  Sem o arquivo, todas as skills de `.agents/skills/` são do catálogo, como hoje.

## Capabilities

### Modified Capabilities

- `catalogo-de-apoio` (requisito "Skills citadas e órfãs").

## Fora de escopo

- Instalar, atualizar ou remover skills de terceiros.
- Conferir o `computedHash` ou a origem registrados no `skills-lock.json`.
- Mudar onde as skills ficam.
