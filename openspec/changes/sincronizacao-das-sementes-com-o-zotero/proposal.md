# Proposal

## Why

Hoje a semente nova entra primeiro no Zotero, à mão, pela varinha "Adicionar item por
identificador". Só depois vêm `sementes copiar`, `sementes metadados` (duas vezes) e
`sementes completar --gravar`, e por último a tabela no arquivo de sementes. Quem decide o
conjunto, porém, é o arquivo de sementes: o Zotero guarda os dados. Com o fluxo atual, a
coleção e o arquivo só se alinham à mão e item a item. Retirar uma semente exige ainda um
`--retirar DOI` por item. O pesquisador decidiu, em 2026-12-01, que o arquivo de sementes
comanda a coleção e que um só subcomando faz o alinhamento e aciona o complemento.

## What Changes

- **Subcomando novo `sementes sincronizar`.** Compara o arquivo de sementes com a coleção de
  sementes do Zotero e, com `--gravar`, alinha a coleção ao arquivo. Sem `--gravar`, imprime
  o plano e não grava nada no Zotero nem na cópia.
- **Arquivo de sementes parametrizável.** Por padrão, o de `[documentos] sementes`;
  `--sementes CAMINHO` o substitui naquela execução, e o mesmo arquivo vale em todas as
  etapas encadeadas.
- **Semente sem item na coleção.** Procura-se o DOI na biblioteca do grupo. Com exatamente
  um item, ele é acrescentado à coleção. Sem item, cria-se o item com os metadados do registro
  do DOI (Crossref ou OpenAlex): tipo, título, autores, ano, veículo, volume, número, páginas e
  DOI. Mais de um item com o DOI, ou registro sem título, autor ou ano, fica como pendência,
  sem escolha nem item incompleto.
- **Item da coleção fora do arquivo de sementes.** É retirado da coleção, nunca da biblioteca.
  Até aqui, isso só acontecia por `sementes completar --retirar DOI`.
- **Encadeamento.** Depois do alinhamento, o comando roda, em sequência, `sementes copiar`,
  `sementes metadados` (OpenAlex), `sementes metadados --fonte crossref` e
  `sementes completar --gravar`. O pedido citava `sementes metadados --gravar`, que não
  existe: `metadados` só grava o cache, e quem grava no Zotero é `completar --gravar`. Cada
  etapa continua falhando por conta própria, e a primeira falha interrompe as seguintes,
  nomeando a etapa.
- **Spec `interface-de-comando`.** Retira-se a proibição de `sementes sincronizar`. A
  proibição vinha do subcomando antigo, que reconciliava `data/sementes.json` e foi retirado
  com esse arquivo. O nome volta com outro significado, e o cenário "Sincronização retirada"
  sai.
- **Decisão anterior revista.** A change `reestruturacao-do-conjunto-semente` (D9) recusou
  "um só comando que consulta e grava" para que cada falha ficasse numa etapa. Esta change
  mantém as etapas separadas por dentro e para na primeira falha, nomeando a etapa.
- **Subcomandos absorvidos.** `sementes copiar`, `sementes metadados` e `sementes completar`
  deixam de existir (decisão do pesquisador, 2026-12-01): a cópia, os metadados e o
  complemento passam a ser etapas de `sementes sincronizar --gravar`, único ponto de entrada
  da coleção de sementes. Saem com eles `completar --retirar`, coberto pelo alinhamento, e
  `metadados --todas`. As mensagens que indicavam esses subcomandos passam a indicar
  `sementes sincronizar --gravar`.
- **Documentação.** Mudam o guia (passo "Definir conjunto semente"), a skill
  `definir-conjunto-semente` §4, o `README.md` e o catálogo, que é regenerado.

Fora do escopo:
- a regra de que a leitura casa semente e item pelo DOI e reprova a semente sem item;
- a conferência dos dados do item contra a fonte (`verificacao`), que continua com o
  pesquisador.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `metadados-das-sementes`: novos requisitos para a sincronização da coleção pelo arquivo de
  sementes, a busca do DOI na biblioteca, a criação do item pelo registro do DOI, a retirada
  dos itens fora do arquivo e o encadeamento do complemento.
- `interface-de-comando`: `sementes sincronizar` entra na lista dos subcomandos canônicos, e
  `sementes copiar`, `sementes metadados` e `sementes completar` saem dela e passam a ser
  recusados; a proibição antiga de `sementes sincronizar` sai, e entra o cenário da ajuda.
- `acesso-ao-zotero`, `leitura-do-protocolo`, `derivacao-das-expressoes` e
  `analise-da-sensibilidade`: os requisitos que citavam os subcomandos absorvidos passam a
  citar `sementes sincronizar`.

## Impact

- Código: `src/rsl/zotero.py`, com a busca na biblioteca, a criação, o acréscimo e a
  retirada na coleção; `src/rsl/metadados.py`, com o uso da consulta para a semente ainda sem
  item; `src/rsl/__main__.py`, com o registro do subcomando; `src/rsl/leitura.py`, com a
  leitura das sementes sem o casamento com a cópia; e o autoteste do Zotero, com servidor
  simulado.
- Zotero: escrita na coleção de sementes e criação de item na biblioteca do grupo, pela via
  de `[zotero] acesso`, com as regras de acesso de sempre.
- Fontes externas: Crossref e OpenAlex, uma consulta por vez, para as sementes sem item.
- Documentos: `docs/procedimentos.md`, a skill `definir-conjunto-semente`, o `README.md` e o
  bloco do catálogo.
