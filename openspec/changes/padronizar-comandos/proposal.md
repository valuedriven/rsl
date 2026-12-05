# Proposal

## Why

Os comandos não seguem padrão (grupos por ação, por métrica ou mistos, ações em opções,
`SIGLA` e `BASE` para o mesmo alvo), e chamar um script exige lembrar cada exceção.

## What Changes

- **BREAKING** — subcomando `<componente> <ação>`, com verbo e placeholder de listas
  fechadas; nome antigo sai com USO, sem alias.
- `validar` substitui `conferir`.
- Execuções, registros, medidas, pendências, dependências e autoteste ganham componente.
- `termos buscar --sugerir` e `--versao` viram ações.
- `conferencia simular` se divide em `sensibilidade diagnosticar` e
  `sensibilidade simular --termo`.
- Conferência reprova verbo ou placeholder fora das listas.

Fora de escopo: `busca iniciar`, `sondar` e `gerar` (`superficie-da-busca`); nomes de
skills e arquivos; comportamento, salvo a divisão da sensibilidade; `data/historico.md`.

## Capabilities

### New Capabilities

### Modified Capabilities
- `interface-de-comando`: lista canônica, nomeação, placeholders, nomes antigos recusados.
- `analise-da-sensibilidade`: análise e simulação em ações separadas.
- `validacao-terminologica`: versão e sugestão como ações.
- Só citação pelo nome novo: `anatomia-da-perda`, `avaliacao-do-projeto`,
  `cascata-dos-artefatos`, `estado-calculado-da-sintaxe`, `acesso-ao-zotero`,
  `sondagens-por-base`, `derivacao-das-expressoes`, `gramatica-do-protocolo`,
  `leitura-do-protocolo`, `metadados-das-sementes`, `controle-de-duplicatas`,
  `relatorio-de-indicadores`, `cobertura-por-base`, `geracao-das-strings`,
  `pasta-de-busca-por-base`, `catalogo-de-apoio`, `geracao-dos-procedimentos`,
  `panorama-do-projeto`, `fonte-do-procedimento`, `registro-das-execucoes`,
  `complemento-dos-registros`.

## Impact

Parser, ajuda, autoteste, specs, skills, guia, README, `OPENCODE.md`, fontes das bases,
`docs/avaliacao.toml`, `data/pendencias.json`.
