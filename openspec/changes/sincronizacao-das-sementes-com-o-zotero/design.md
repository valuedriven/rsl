# Design

## Context

Ver proposal.md, seção Why. Estado atual, verificado no código:

- `ctx.protocolo()` lê o arquivo de sementes e casa cada semente com o item da cópia
  (`junta_zotero`). Semente sem item reprova com DADOS. Por isso `sementes metadados` e
  `sementes completar`, que dependem de `ctx.protocolo()`, não rodam enquanto houver semente
  sem item: a sincronização não pode começar por eles.
- `zotero.py` já tem o cliente das duas vias, com uma requisição por vez e sem nova tentativa.
  Tem também a leitura da coleção (`le_colecao`), a conferência da coleção
  (`confere_colecao`), o casamento pelo DOI normalizado (`doi_do_item`, `por_doi`), a
  gravação item a item com controle de versão (`aplica`, `corpo_da_acao`), a retirada da
  coleção por PATCH de `collections` e o ponto de restauração.
- `metadados.py` já tem a consulta a uma fonte por DOI (`consulta`), o cache por fonte e a
  pausa entre consultas.
- `contexto.com_sementes(texto)` dá um contexto com outro texto de sementes em memória, e
  `ctx.zotero` guarda em memória a cópia lida.

Fluxo de dados:

```
 arquivo de sementes ──(leitura sem casamento)──┐
 coleção (GET, via [zotero] acesso) ────────────┼─► plano: acrescentar | criar | retirar | pendência
 biblioteca (GET por DOI, 1 por semente) ───────┤
 Crossref → OpenAlex (1 por semente sem item) ──┘        │ --gravar
                                                         ▼
       ponto de restauração → PATCH/POST item a item → copiar → metadados → metadados
       --fonte crossref → completar --gravar   (para na primeira falha)
```

## Goals / Non-Goals

**Goals:**
- O arquivo de sementes comanda a pertença à coleção; o Zotero continua sendo a fonte dos
  dados bibliográficos.
- Reaproveitar as peças existentes, sem caminho de escrita novo para o que já existe.

**Non-Goals:**
- Alterar dado bibliográfico de item já existente. A sincronização só cria, acrescenta à
  coleção e retira dela; o complemento continua sendo de `completar`.
- Marcar `verificacao`: o item criado pelo comando continua com a conferência a cargo do
  pesquisador.
- Apagar item da biblioteca, em qualquer caso.

## Decisions

**D1. Leitura das sementes sem o casamento.** Separar, em `leitura.py`, a leitura que valida o
arquivo de sementes contra o protocolo (siglas das bases, facetas, esquema) do casamento com a
cópia. A sincronização usa só a primeira; `ctx.protocolo()` continua fazendo as duas.
- *Alternativa:* exigir que todo item exista antes. Recusada, porque é exatamente o estado que
  o comando cria.

**D2. Busca na biblioteca pelo DOI.** Um `GET {biblioteca}/items?q=<DOI>&qmode=everything`
por semente sem item, só com itens de topo. O resultado é filtrado por
`doi_do_item(item) == DOI normalizado`, porque `q` busca por trecho. **Não está verificado**
que `qmode=everything` alcança o campo DOI nem a linha `DOI:` do *Extra*, na via web e na via
local. A tarefa 1.1 confere isso com uma consulta única antes de qualquer código. Se não
alcançar, a implementação para e as alternativas vão ao pesquisador.
- *Alternativa:* ler a biblioteca inteira e casar localmente. Recusada por ora: é varredura
  da biblioteca, com um pedido por página e volume que cresce com as buscas (AGENTS.md §9).

**D3. Criação pelo Crossref, na falta pela OpenAlex.** O Crossref é o registro da agência do
DOI e traz o autor com sobrenome e prenome, `container-title`, `volume`, `issue` e `page`. Na
OpenAlex o autor vem em nome único (`display_name`) e entraria no campo `name` do criador. A
OpenAlex só se consulta quando o Crossref responde 404 ou chega sem título, autor ou ano.
O ano do Crossref é o de `published-print`, quando há, e, na falta, o de `issued`
(decisão do pesquisador, 2026-12-01).
Outro erro interrompe com FONTE_EXTERNA (spec). Tipos: `journal-article`/`article` →
`journalArticle`; `proceedings-article` → `conferencePaper`; `book-chapter` → `bookSection`;
outro tipo → `journalArticle`, com o tipo de origem no relato. Cada tipo recebe só os campos
que o Zotero admite nele. A criação é um `POST {biblioteca}/items` com um item por pedido,
`collections = [coleção de sementes]` e `Zotero-Write-Token`. Resposta com `failed` ou sem
`successful` interrompe. As respostas brutas vão ao cache de `[dados] metadados/<fonte>/`, no
mesmo nome que `metadados` usa. Assim a etapa encadeada não repete a consulta.
- *Alternativa:* OpenAlex primeiro, na mesma ordem de `metadados`. Recusada, porque os
  autores sem separação de sobrenome desfiguram a `referencia_curta` conferida pela leitura.
  A ordem é técnica e reversível, e fica para a revisão do pesquisador.

**D4. Acréscimo e retirada por PATCH de `collections`.** Com `If-Unmodified-Since-Version`,
reaproveitando `aplica`. O corpo da ação passa a aceitar acrescentar a coleção, além de
retirá-la. A retirada da sincronização vale para todo item de topo fora do arquivo, inclusive
o sem DOI (decisão do pesquisador). `completar --retirar` continua como está.

**D5. Ordem de gravação.** Primeiro os acréscimos, depois as criações e por último as
retiradas. Interrompida a gravação, a coleção nunca fica com menos sementes do arquivo do que
tinha antes.

**D6. Ensaio com leitura externa.** Sem `--gravar`, o comando lê a coleção, busca na
biblioteca e consulta o Crossref e a OpenAlex para poder dizer "criar" ou "pendência". Só o
cache de metadados, que é temporário, se grava, como já faz `metadados` sem opção. Nada vai
ao Zotero nem à cópia.
- *Alternativa:* ensaio sem rede, com a ação "procurar" no lugar de "acrescentar/criar".
  Recusada, porque o plano não permitiria revisar o que será criado.

**D7. Encadeamento no mesmo processo.** As etapas rodam como chamadas às funções existentes
(`copia`, `metadados`, `completa`), com um contexto novo depois da cópia. O contexto antigo
guarda em memória a cópia anterior. Com `--sementes`, todas recebem `ctx.com_sementes(texto)`.
Cada etapa imprime um cabeçalho com o nome do subcomando, e a exceção sobe com o código da
etapa, prefixada por ela. Semente pendente, depois da cópia, levanta DADOS antes de
`metadados`.

**D8. `--sementes` e o arquivo configurado.** Quando `--sementes` aponta outro arquivo que não
o de `[documentos] sementes`, o comando avisa no início e no fim. A coleção passa a refletir
esse arquivo, e os demais comandos, que leem o arquivo configurado, podem reprovar com DADOS.
O caminho tem de estar dentro da raiz do projeto, como os demais caminhos de documento.

**D9. Desambiguação de "sincronizar".** O `README.md` e a skill `definir-conjunto-semente`
usam "sincronizar o Zotero" para a sincronização do cliente com o servidor. Essas menções
passam a "sincronizar o cliente do Zotero com o servidor", e "sincronizar" sozinho fica para
o subcomando.

**D10. Um só ponto de entrada.** `sementes copiar`, `sementes metadados` e `sementes completar`
saem do CLI (decisão do pesquisador, 2026-12-01); as funções continuam internas, como etapas
de `sementes sincronizar --gravar`, com os nomes "cópia da coleção", "metadados pela
OpenAlex", "complemento do resumo pelo Crossref" e "complemento do Zotero". A retirada item a
item (`completar --retirar`) e a reconsulta (`metadados --todas`) saem: a retirada é do
alinhamento, e a reconsulta se faz apagando o cache. O comando que as mensagens indicam para
refazer a cópia é `sementes sincronizar --gravar`. Os nomes absorvidos entram nos nomes
antigos recusados do autoteste.
- *Alternativa:* mantê-los como comandos transversais. Recusada pelo pesquisador: o guia
  continuaria oferecendo caminhos paralelos ao `sincronizar`.

**D11. Biblioteca própria das sementes.** A biblioteca das sementes é separada da das buscas
(decisão do pesquisador, 2026-12-01). Com a mesma biblioteca, o acréscimo reaproveitaria
registros das coleções de execução, e o complemento gravaria neles etiquetas da OpenAlex que
`busca obter` reexportaria como palavras-chave das bases.

## Risks / Trade-offs

- [`q` não alcança o DOI] → tarefa 1.1, com consulta única e parada se falhar (D2).
- [Item criado com metadados piores que os da varinha do Zotero] → o relato nomeia a fonte, e
  `verificacao` continua com o pesquisador. A skill manda conferir o item criado contra a
  fonte (`conferir-referencia`).
- [Item de topo sem DOI, como um PDF solto, retirado sem querer] → o plano o lista no ensaio
  pela chave e pelo título, a retirada não apaga o item da biblioteca e o ponto de restauração
  guarda a cópia anterior.
- [Duplicata na biblioteca criada pelo comando] → a criação só ocorre quando a busca não acha
  o DOI. Item com o DOI só no *Extra* depende de D2 alcançá-lo.
- [Via web sem ver edição recente] → a mesma premissa de `copiar`: sincronizar o cliente com
  o servidor antes (README).
- [Escrita por engano em lote] → uma requisição por vez, controle de versão, parada sem nova
  tentativa e ponto de restauração antes da primeira escrita.

## Migration Plan

Não há dado a migrar. Os subcomandos atuais continuam válidos. Para reverter, basta retirar o
subcomando; os itens criados ficam na biblioteca, e a cópia anterior está no ponto de
restauração.
