# Proposta

## Por quê

A STR fica no singular, então o `termos ensaiar` não encontra `trilhas de aprendizagem` na
SE15 e aponta lacuna falsa. Pôr o plural na STR duplicaria termos nas bases, que partem
dela. Decisões do pesquisador (2026-12-13): a STR e a string de cada base derivam do quadro;
a STR traz o plural explícito por regra; plural indecidível reprova.

## O que muda

- A STR traz, logo após cada termo, o plural por regra ou pela contagem declarada.
- Plural indecidível sem exceção reprova a geração e a validação da STR.
- A string por base parte do quadro menos os subsumidos, e não da STR. Nenhuma muda.
- A cobertura por base ignora as formas de plural da STR.
- O `termos ensaiar` passa a encontrar o plural.
- A STR serve à validação e ao ensaio; em consulta, sem expectativa de sucesso.

## Fora de escopo

Subsunção por base, truncamento na STR, resumo em outros idiomas, lacunas de FCT3 e FCT4.

## Capacidades

### Novas capacidades

Nenhuma.

### Capacidades modificadas

- `geracao-das-strings`: STR com plural; indecidível reprova.
- `flexao-dos-termos`: a reprovação alcança a STR.
- `engine-de-derivacao`: parte do quadro.
- `cobertura-por-base`: vigente sem o plural da STR.
- `metadados-das-sementes`: ensaio encontra o plural.

## Impacto

`geracao.py`, `adaptadores/`, `cobertura.py`, `dominio/termos.py`, autoteste, README,
skills e regravação da STR pelo pesquisador.
