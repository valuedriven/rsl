# Proposal

## Why

Os comandos não seguem padrão (grupos por ação, por métrica ou mistos, ações em opções,
`SIGLA` e `BASE` para o mesmo alvo), e chamar um script exige lembrar cada exceção.

## What Changes

- **BREAKING** — subcomando `<componente> <ação>`, com verbo e placeholder de listas
  fechadas; nome antigo sai com USO, sem alias.
- `validar` substitui `conferir`.
- Execuções, deduplicação, complemento, derivação, indicadores, medidas de qualidade, pendências,
  dependências e autoteste ganham componente próprio.
- `termos buscar --sugerir` e `--versao` viram ações.
- `BASE` designa só base de busca.
- Conferência reprova verbo ou placeholder fora das listas.

Fora de escopo: `busca iniciar`, `busca sondar`, `busca gerar` (decisão preservada de
`superficie-da-busca`); nomes de skills e de arquivos; comportamento; `data/historico.md`.

## Capabilities

### New Capabilities

### Modified Capabilities
- `interface-de-comando`: lista canônica, nomeação, nomes antigos recusados.
- Só citação pelo nome novo: `anatomia-da-perda`, `avaliacao-do-projeto`,
  `cascata-dos-artefatos`, `analise-da-sensibilidade`, `estado-calculado-da-sintaxe`,
  `acesso-ao-zotero`, `sondagens-por-base`, `derivacao-das-expressoes`,
  `gramatica-do-protocolo`, `leitura-do-protocolo`, `metadados-das-sementes`,
  `controle-de-duplicatas`, `relatorio-de-indicadores`, `cobertura-por-base`,
  `geracao-das-strings`, `pasta-de-busca-por-base`, `catalogo-de-apoio`,
  `geracao-dos-procedimentos`, `validacao-terminologica`, `panorama-do-projeto`,
  `fonte-do-procedimento`, `registro-das-execucoes`, `complemento-dos-registros` (após arquivada).

## Impact

Parser, ajuda, autoteste, specs, skills, guia, README, `OPENCODE.md`, fontes das bases,
`docs/avaliacao.toml`, `data/pendencias.json`. Depende de `enxugar-guia-de-procedimentos`
e do arquivamento das duas changes ativas.
