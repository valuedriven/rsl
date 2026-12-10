# Design

## Context

Ver `proposal.md`. Estado de partida: o registro central `execucao/auditoria_corpus/registro_coleta.toml`
(`[execucao] registro`) tem `[bases.BDn]` com `base` (a sigla) e `[[bases.BDn.execucoes]]`; os
`id` (`EX1`…) já são por base e repetem entre bases. Escrevem nele `execucoes importar`, a
deduplicação e o expurgo, pela gravação por bloco de `busca/registro_toml.py`. O cliente do
Zotero lê coleção, subcoleções e versões, mas não filtra itens por etiqueta.

A change parte do `main` com a 04 arquivada (decisão do pesquisador): a forma da pasta da base
já está em `adaptadores/esquema.py` e a gramática se monta dos donos.

Decisões do pesquisador (2026-12-10): registro em TOML; o mapeamento sai da
`extracao-e-busca-retrospectiva` e entra aqui; nenhuma etapa posterior à identificação existe
hoje no Zotero; 04 antes da 05.

## Goals / Non-Goals

**Goals:** registro por base sem mudar o esquema de uma execução; contagens PRISMA com origem
rastreável e repetíveis sem o Zotero.

**Non-Goals:** desenhar o fluxograma (imagem ou figura do relatório); contar motivos de
exclusão; criar coleções ou etiquetas no Zotero — o comando só lê.

## Decisions

1. **`execucoes.toml` na pasta da base, raiz `[[execucoes]]`.** Some o nível `bases.BDn` e o
   campo `base`: a pasta já identifica a base. Alternativa: manter `[bases.BDn]` em cada
   arquivo — redundante e abre a divergência entre pasta e campo. O nome curto segue os
   demais arquivos da pasta. O arquivo é opcional: nasce na primeira importação, como o
   `procedimento.md` nasce na primeira geração.

2. **Leitura agregada atrás de uma só entrada.** Os consumidores de hoje (análises,
   `pendencias`, cobertura, deduplicação) leem o registro inteiro. Uma função do pacote de
   busca reúne os `execucoes.toml` das bases do protocolo na mesma estrutura em memória que o
   registro central dava, e a gravação recebe a base e grava só o arquivo dela, com a mesma
   troca por bloco. Assim a mudança fica no leitor e no gravador, não em cada consumidor.
   Alternativa: cada consumidor abrir os arquivos — espalha o caminho e duplica a regra de
   ausência.

3. **Recusa da chave antiga por construção.** `[execucao] registro` entra nas chaves
   retiradas da configuração, com mensagem que nomeia o arquivo novo; o registro central
   esquecido reprova como arquivo fora das chaves, pela conferência que já existe. Sai a
   recusa do registro em JSON, que fica coberta pela recusa da chave.

4. **Migração por script da change, conferida por igualdade.** `scripts/migra_registro_por_base.py`
   (na pasta da change) lê o registro central, grava um `execucoes.toml` por base e confere que
   a leitura agregada dos arquivos novos devolve as mesmas execuções, campo a campo, antes de
   apagar o central. Repete o padrão de `registro-das-execucoes-em-toml`.

5. **Mapeamento e instantâneo em `auditoria_corpus/`.** `[execucao] mapeamento_zotero =
   "execucao/auditoria_corpus/mapeamento_zotero.toml"` (editado pelo pesquisador) e
   `[execucao] instantaneo_prisma = "execucao/auditoria_corpus/instantaneo_prisma.toml"`
   (escrito só por `corpus contar --gravar`). Ambos podem faltar: com nenhuma etapa existente,
   o mapeamento nasce quando o pesquisador criar a primeira coleção ou etiqueta, e a pasta
   continua fechada.

6. **Identificação e duplicatas vêm do registro, não do Zotero.** Depois da deduplicação, a
   coleção de uma execução tem menos itens que os lidos, então contar a coleção subestimaria a
   identificação. `registros_lidos` e `duplicatas_removidas` já são versionados; o instantâneo
   guarda só as etapas mapeadas.

7. **Etapa = itens que chegaram a ela.** Triados = conjunto da triagem; excluídos na triagem =
   triados menos texto completo; e assim por diante. A conferência de inclusão entre etapas e a
   da triagem contra a identificação depurada reprovam, sem corrigir (AGENTS.md §4 e §8). Essa
   leitura das etapas é convenção operacional, conferível pelo pesquisador antes do apply.

8. **Leitura por etiqueta no cliente do Zotero.** Função nova que lista as chaves dos itens da
   biblioteca com uma etiqueta (`/items/top?tag=`), paginada como a leitura de coleção, na via
   configurada e sob as regras de acesso que o cliente já aplica (uma requisição por vez, sem
   nova tentativa salvo erro transitório). `/items/top` deixa de fora os anexos e, por padrão,
   os itens na lixeira.

9. **Comando no grupo `corpus`.** Nome previsto pela 06 para o grupo da entidade; evita
   renomear o comando logo depois.

10. **Specs que citam `[execucao] registro`.** `cobertura-por-base`, `derivacao-das-expressoes`,
    `sondagens-por-base`, `geracao-dos-procedimentos`, `interface-de-comando`,
    `gramatica-do-protocolo` e `relatorio-de-indicadores` recebem delta MODIFIED no apply,
    trocando a chave pelo registro da pasta da base, sem renomear cenário (precedente:
    `registro-das-execucoes-em-toml`, tarefa 2.1).

## Risks / Trade-offs

- [Via local do Zotero sem o filtro por etiqueta] → conferir no autoteste sintético e, na
  primeira etapa real, comparar com a contagem da interface; se a via local não filtrar, a
  leitura por etiqueta recusa com mensagem que nomeia a via, sem trocar de via.
- [Conjunto da triagem com itens de outras origens (sementes, busca retrospectiva)] → aparecem
  como divergência da triagem; tratá-los é das "outras fontes" do PRISMA, fora de escopo.
- [Conflito com a 04 se a ordem não for respeitada] → a tarefa 1.1 confere que a 04 está
  arquivada no `main` antes de criar a branch.

## Migration Plan

1. Implementação e autoteste no worktree da change.
2. Migração do registro real por script, com conferência de igualdade; `[execucao] registro`
   sai da configuração; `dados validar`, `documentos validar` e as análises sem diferença de
   saída em relação ao `main`.
3. Reversão: o `git revert` do merge devolve o registro central e a chave.
