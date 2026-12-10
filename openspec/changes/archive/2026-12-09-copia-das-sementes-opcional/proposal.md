# Proposal

## Why

A leitura das sementes depende hoje de uma cópia em `[temporarios] zotero`: quase todo
subcomando sai com DADOS sem ela, e a cópia precisa ser mantida e conferida para não envelhecer.
O Zotero já é a fonte única dos dados; a cópia é uma segunda cópia deles. Ler a coleção viva por
padrão elimina essa duplicação e o risco de analisar dados defasados. A cópia passa a ser um
instantâneo opcional, para quando o pesquisador precisa trabalhar sem rede.

## What Changes

- **BREAKING** Todo subcomando que lê sementes lê a coleção viva do Zotero, pela via de
  `[zotero] acesso`, por padrão; a leitura viva MUST NOT gravar `[temporarios] zotero`.
- **BREAKING** `--copia` faz o subcomando ler o instantâneo de `[temporarios] zotero`, sem
  acesso à rede; ausente ou ilegível, sai DADOS, nomeando `sementes sincronizar --gravar`.
- **BREAKING** A cópia deixa de ser conferida, baixada ou regravada pelas análises: ela é um
  instantâneo opcional, gravado só por `sementes sincronizar --gravar`.
- **BREAKING** `--force` continua valendo para as cópias das execuções; não baixa nem regrava o
  instantâneo das sementes.
- A saída diz a origem das sementes: Zotero vivo (via, coleção, versão e data e hora) ou
  instantâneo (via e data e hora), sem conferência.
- O marcador lateral do instantâneo continua sendo gravado por `sementes sincronizar --gravar`;
  a leitura com `--copia` não o usa.

## Capabilities

### Modified Capabilities

- `metadados-das-sementes`: leitura viva por padrão; instantâneo opcional com `--copia`.
- `acesso-ao-zotero`: leitura das sementes pela via configurada em todo subcomando; `--copia`
  como exceção explícita, e conferência apenas das cópias de execução.
- `leitura-do-protocolo`: dados bibliográficos das sementes vindos da leitura viva ou do
  instantâneo.
- `derivacao-das-expressoes`: sementes vivas por padrão ou do instantâneo com `--copia`.
- `analise-da-sensibilidade`: ordem de leitura por semelhança com as sementes lidas.
- `relatorio-de-indicadores`: sementes vivas por padrão ou do instantâneo com `--copia`; cópias
  de execução continuam conferidas.
- `panorama-do-projeto`: visão geral sem escrita, que lê as sementes vivas ou do instantâneo e
  não confere cópias de execução.
- `interface-de-comando`: ajuda do panorama e do ensaio seco declaram a leitura viva e o
  `--copia`; `--force` vale só para as cópias de execução.

## Fora de escopo

- O cache das execuções, que continua obtido e conferido como hoje; as changes ativas de TOML e
  caminho literal; migração de dados.

## Impact

- `Contexto.zotero`, `__main__.py`, `busca/copias.py`, `zotero.py`, `metadados.py`,
  `busca/sensibilidade.py`, `avaliacao/estado.py`, as ajudas de `--force`, o catálogo
  (`protocolo/guia_execucao.md`), o histórico de decisões e o autoteste.
