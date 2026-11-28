# Design

## Context

Motivação em `proposal.md`. Estado de partida, depois da change `zotero-como-fonte-unica`
(arquivada em 2026-11-28):

- a pasta de `[dados] temporarios` (`tmp/`) existe, está no `.gitignore` e a configuração
  reprova `[dados] execucoes` fora dela (`config._temporarios`);
- a cópia da coleção de sementes continua versionada em `data/zotero_sementes.json`
  (`[dados] zotero`), gravada por `sementes copiar` e regravada por `sementes completar
  --gravar`;
- as respostas da OpenAlex e do Crossref ficam em `[dados] evidencia`/`openalex/` e
  `/crossref/`, nomeadas pelo DOI; são lidas por `sementes metadados` (o que falta consultar),
  `sementes completar` (o plano) e `projeto pendencias`;
- `[dados] evidencia`/`referencias/` guarda quatro respostas `SEn_crossref.json` da
  conferência de referências, gravadas pelo agente a pedido; nenhum subcomando as lê, só
  `dados conferir` (regra de semente retirada);
- `sementes completar --gravar` guarda a cópia corrente em `[dados] evidencia`/`zotero/` antes
  de gravar (`ponto_de_restauracao`).

`[dados] evidencia` também guarda a evidência dos instrumentos de controle terminológico e das
sondagens, que esta change não toca.

## Goals / Non-Goals

**Goals:**

- nenhum arquivo de semente gravado por subcomando fica versionado; o que é versionado das
  sementes é só o juízo do pesquisador (`docs/conjunto_semente.toml`);
- os caminhos novos são impedidos de cair em `data/` por construção (configuração), não por
  conferência posterior;
- migração sem nova consulta à rede: os arquivos existentes vão para o cache.

**Non-Goals:**

- mudar o esquema de `docs/conjunto_semente.toml` (D5);
- mudar o cliente do Zotero, as vias ou a escrita (change 1);
- mudar a regra de retirada de semente quanto a `data/historico.md` e `data/pendencias.json`
  (passos 3 e 4 da skill): só o passo da evidência muda;
- conferir o conteúdo de `[dados] temporarios`.

## Decisions

As decisões D1 a D5 são do pesquisador (2026-11-28), tomadas sobre as alternativas
apresentadas; nenhuma gera entrada em `data/historico.md` (decisão de ferramenta e de
curadoria de artefato).

### D1. Cópia da coleção em `tmp/`

`[dados] zotero = "tmp/zotero_sementes.json"`. A chave e o nome do arquivo ficam; muda só o
valor. O arquivo atual é movido para o caminho novo (não se apaga: é a mesma cópia, com a
mesma versão) e sai do controle de versão.

Consequência aceita: clone novo não roda análise de sementes, nem `projeto autoteste`, que lê
a cópia real, antes de `sementes copiar`; a saída já indica o comando (requisito "Comandos de
análise não consultam o Zotero", cenário "Cópia ausente"). A reprodutibilidade passa a
depender do Zotero, que é canônico; a cópia continua registrando a versão da biblioteca, e as
análises continuam imprimindo a data e hora da cópia lida.

### D2. Respostas da OpenAlex e do Crossref como cache

Chave nova `[dados] metadados = "tmp/metadados"`, com as subpastas `openalex/` e `crossref/` e
os mesmos nomes de arquivo (DOI normalizado; marcador `.404`). Os arquivos atuais são movidos
para lá, sem nova consulta.

As pendências da OpenAlex ("sem resposta", "sem registro", "resumo ausente na OpenAlex",
"resumo ausente em todas as fontes") só se calculam quando o cache tem resultado da OpenAlex de
alguma semente. Sem nenhum, o cache é tratado como ausente, e não como consulta interrompida
para todas: clone novo não acusa as 19 sementes. O que se calcula da cópia (resumo ou
palavras-chave ausentes no item) continua valendo sempre.

Alternativas apresentadas: cache com as pendências de hoje (clone novo acusaria todas as
sementes como não consultadas); manter versionadas (a change trataria só a cópia).

`sementes completar` sem nenhum resultado no cache relata a falta e indica `sementes
metadados`; com `--gravar`, não grava resumo nem palavras-chave (essa parte do plano seria
vazia de qualquer forma; o relato evita que pareça "nada a completar"). A retirada com
`--retirar` não depende das respostas e continua valendo sem cache (emenda do pesquisador,
2026-11-28).

### D3. Prova da conferência de referências expurgada

Os quatro arquivos de `referencias/` são apagados, e a regra de `dados conferir` que os
conferia sai (`problemas_evidencia`, `_evidencia_por_doi`, `SUBPASTA_REFERENCIAS`). Fundamento:
a verificação é a declaração booleana do pesquisador, que "basta, sem registro de onde e como
se conferiu" (requisito "Verificação declarada pelo pesquisador"); a prova não sustenta mais
nenhuma informação vigente.

Com D2 e D3, a regra de semente retirada inteira sai (REMOVED em `leitura-do-protocolo`): o
cache de semente retirada não entra em cálculo nenhum, porque as respostas se leem só para os
DOIs do arquivo de sementes.

Não se acrescenta conferência de "subpasta de semente em `[dados] evidencia`": o que impede a
volta é a configuração (D4), que não deixa os caminhos de gravação apontarem para `data/`; a
pasta antiga só existiria por migração incompleta, conferida uma vez na tarefa de migração.

### D4. Pontos de restauração em `tmp/` e regra única dos caches

Chave nova `[dados] restauracao = "tmp/restauracao"`; o ponto de restauração continua sendo
gravado antes da primeira escrita de `sementes completar --gravar`, com o mesmo nome
(`<stem da cópia>_antes_<AAAAMMDDTHHMMSS>.json`). Os quatro arquivos de `[dados]
evidencia`/`zotero/` são apagados, não movidos, como decidido: são de 26 e 27/11, e o estado
vigente está no Zotero; continuam recuperáveis pelo histórico do git.

Alternativas apresentadas: eliminar o ponto de restauração; sondar antes se a escrita local do
Zotero 10 oferece desfazer (não verificado). A gravação só acrescenta e a retirada só tira da
coleção, mas o ponto continua sendo a única forma local de ver o estado anterior à escrita.

`config._temporarios` passa a conferir uma lista de chaves que têm de ficar dentro de
`[dados] temporarios`: `execucoes`, `zotero`, `metadados`, `restauracao`. A mensagem nomeia a
chave. É a garantia por construção da change.

### D5. Esquema do arquivo de sementes mantido

A revisão pedida na proposta foi feita: o esquema já é mínimo. `referencia_curta` é o único
campo derivável do Zotero, mas serve à leitura humana e já é conferida contra o item; as notas
de SE16 a SE18 são juízo do pesquisador. Nada muda no arquivo nem na gramática.

## Risks / Trade-offs

- [Clone novo sem rede ou sem Zotero não roda análises nem autoteste] → é a consequência de
  ter o Zotero como canônico, já aceita na change 1 para as exportações; a mensagem de cópia
  ausente indica o comando.
- [Resultado de aderência deixa de ser reproduzível só pelo repositório] → a cópia registra a
  versão da biblioteca e a data e hora, impressas pelas análises; quem precisa reproduzir uma
  medição antiga precisa do Zotero naquela versão. Não há mitigação dentro do escopo.
- [Cache de metadados apagado faz as pendências da OpenAlex sumirem] → é o comportamento
  decidido (D2); `sementes metadados` refaz o cache, uma consulta por vez.
- [Autotestes que gravam em `[dados] evidencia`/`zotero/` ou leem `referencias/`] → os casos
  passam a usar os caminhos novos; os de `problemas_evidencia` saem junto com a regra, e o caso
  novo da configuração prova que cada chave fora de `temporarios` reprova.

## Migration Plan

1. Guardar a linha de base (`aderencia medir`, `projeto pendencias`) antes de qualquer
   alteração.
2. Cada arquivo se move, ou se apaga, na mesma tarefa que muda o caminho que o lê, para que
   nenhuma tarefa rode com o caminho novo e o arquivo no velho: a cópia com `[dados] zotero`;
   `openalex/` e `crossref/` para `tmp/metadados/` com `[dados] metadados`; `zotero/` com
   `[dados] restauracao`; `referencias/` com a retirada da regra. No fim, conferir que as duas
   saídas da linha de base se repetem.
3. Commit pelo pesquisador: os arquivos movidos aparecem como removidos do controle de versão.

Reversão: devolver os valores antigos das chaves no `config.toml` e mover os arquivos de volta
de `tmp/` (os apagados em `referencias/` e `zotero/` ficam no histórico do git).
