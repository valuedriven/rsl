# Proposal

## Why

A execução das expressões nas bases grava as exportações em `data/execucoes/`, fora do git,
e o registro dela, `data/registro_execucao.json`, mistura execuções com sondagens de sintaxe
e carrega prosa repetida. Com o Zotero como fonte única, cada execução vira uma coleção no
Zotero, o registro guarda só os metadados mínimos para rastreabilidade, e a deduplicação passa
ao Zotero.

## What Changes

- Cada exportação de uma execução vira uma coleção no Zotero, nomeada com o identificador da
  execução. A importação é automática pela API, com a exportação convertida em item do
  Zotero.
- **BREAKING**: o registro das execuções sai de `data/registro_execucao.json` para
  `data/execucoes.json`. Por base e por execução, ele guarda o identificador, a expressão,
  o texto completo da consulta, os filtros, a data e hora, o retorno, os registros lidos e a
  coleção do Zotero. Deixam de existir `forma`, `mede`, `origem`, o caminho de arquivo e as
  observações em prosa.
- `data/execucoes.json` é de uso exclusivo do fluxo de execução: a base do registro tem só
  `base` e `execucoes` (esquema fechado), e a citação de execução resolve só nele. As
  sondagens ficam em `data/sondagens.json`, da change `recursos-das-sondagens`, que nenhum
  passo desta change lê nem altera.
- O mínimo não fica abaixo do que o PRISMA-S exige para relatar a busca (base, plataforma,
  data, string completa, filtros, número de resultados).
- **BREAKING**: a deduplicação passa a ser feita por script próprio, que move a duplicata
  para a subcoleção `duplicatas` e registra a contagem. `registros_lidos` se grava antes da
  deduplicação, para que o número de duplicatas removidas se calcule.
- Migração das 8 exportações atuais (WoS e Scopus, EB2 a EB5) para o Zotero. Depois dela,
  remoção de `data/execucoes/`.
- Revisar as skills `executar-expressoes-de-busca` e `controlar-duplicatas`.

Sondagem antes da implementação: conferir, numa coleção de teste, se a via configurada cria
item. A sondagem da change anterior mostrou que a API local aceitou criar coleção e recusou
`POST items` com 401, sem causa apurada. Se a via local continuar recusando, a importação usa
a via `web`, escolhida pelo pesquisador, sem troca automática. A sondagem só roda com
autorização do pesquisador.

Fora do escopo: o registro das sondagens (change 5) e as saídas das análises (change 6).
Esta change não gera entrada no `data/historico.md`.

Depende de: `zotero-como-fonte-unica`.

## Capabilities

### New Capabilities
- `registro-das-execucoes`: registro mínimo de cada execução, com o vínculo à coleção do
  Zotero e o identificador da execução.
- `controle-de-duplicatas`: deduplicação feita no Zotero e conferida pelo script, com o
  cálculo das duplicatas removidas.

### Modified Capabilities
- `cobertura-por-base`: a verificação por medição passa a remeter à execução registrada no
  arquivo novo.
- `derivacao-das-expressoes`: retorno declarado e registro de execução ausente passam a
  remeter a `data/execucoes.json`.
- `interface-de-comando`: subcomandos de registro da execução e de conferência da
  deduplicação.
- `leitura-do-protocolo`: o exemplo de nome de arquivo fixado passa a ser o do registro
  novo.

## Impact

- Código: `src/rsl/busca/{execucao,registro,leitores}.py`, `src/rsl/dados.py`
  (`problemas_registro`), autotestes de busca e de dados.
- Dados: `data/registro_execucao.json` (parte das execuções), `data/execucoes/`.
- Configuração: `[dados] registro`, `[dados] execucoes`.
- Skills: `executar-expressoes-de-busca`, `controlar-duplicatas`.
- Sistema externo: coleções de execução no Zotero; plugin Zoplicate.
