# Tarefas

## 1. Base hermética e sementes sintéticas

- [x] 1.1 Criar a branch `16-autoteste-hermetico` e o worktree `../rsl-hermetico` a partir do
      `main` (OPENCODE.md, "Git das changes"). No worktree não há `tmp/` (é ignorado);
      manter assim durante toda a change. Medir `projeto validar --autoteste --tempo` não é
      possível antes (sai DADOS): registrar isso no relatório do bloco.
- [x] 1.2 Criar `src/rsl/autoteste/sinteticos.py` com a geração das sementes sintéticas a
      partir de `ctx.texto_sementes` (forma de `le_copia` em
      `integracoes/zotero/copia.py`; item com `DOI`, `title`, `abstractNote`, `tags`, como
      lê `integracoes/zotero/item.py`, `campos`), validada pelo próprio `le_copia` ao gerar.
- [x] 1.3 Em `autoteste/__init__.py`, na preparação de cada processo de grupo: pasta
      temporária própria, `[temporarios]` e `[saidas]` do contexto-base apontando para ela
      (`temporarios_em`, de `autoteste/busca.py`), instantâneo sintético gravado nela e
      `com_zotero(<sintético>)`; em `_executa` (~549), retirar `ctx._copia(copia=True)` e
      atualizar o comentário (~545).
- [x] 1.4 `autoteste/busca.py`, `_cenario_de_registro` (~2884): deixar de copiar o
      instantâneo real; usar o sintético do contexto-base. Rodar os grupos `sementes`,
      `zotero`, `validacao` e ajustar os casos que dependiam de conteúdo real (conferir
      `sementes.py` ~128 e ~395, `validacao.py` ~2152, `zotero.py` ~297–377), sem mudar o
      defeito que cada um prova.
- [x] 1.5 Rodar o autoteste completo e commitar o bloco. As falhas restantes devem ser só as
      dos cenários de execução e metadados (blocos 2 e 3); listá-las no commit.

## 2. Execuções sintéticas

- [x] 2.1 `autoteste/sinteticos.py`: registro sintético das execuções por base do protocolo
      (ativa da executada, ativa da expressão de controle e uma vencida), cópia RIS de cada
      uma com parte das sementes sintéticas e registros de preenchimento, e marcador de cada
      cópia (`integracoes/zotero/copia.py`, `CAMPOS_MARCADOR`), validados por `le_marcador`
      e pela leitura do registro ao gerar. Reaproveitar `execucao_de_teste`, `_ris` e
      `_ris_sim` de `autoteste/busca.py`.
- [x] 2.2 Substituir `_cenario_com_registro_real`, `_com_registro_do_projeto` e
      `_cenario_com_cache_real` (`autoteste/busca.py`, ~2950–2965) por um cenário com o
      registro e o cache sintéticos; trocar os usos em `autoteste/avaliacao.py` (~490,
      ~948), `autoteste/indicadores.py` (~645) e `autoteste/busca.py` (~3994); remover os
      três auxiliares. Grupos `busca`, `indicadores`, `avaliacao`. Caso que só media dado real
      sai do autoteste, com nota no commit.
- [x] 2.3 Rodar o autoteste completo e commitar o bloco.

## 3. Metadados sintéticos

- [ ] 3.1 `autoteste/sinteticos.py`: respostas da OpenAlex e do Crossref para os DOIs
      sintéticos (200 com resumo, palavras-chave e idioma; um 404 com marcador), gravadas na
      pasta `[temporarios] metadados` do processo e validadas pelos leitores de
      `integracoes/metadados.py` ao gerar.
- [ ] 3.2 `autoteste/zotero.py`, `ctx_metadados` (~378) e os casos de metadados e complemento
      (`sementes sincronizar`, `corpus complementar`): partir do contexto-base e das
      respostas sintéticas; nenhum caso grava sob a pasta de temporários do projeto. Grupo
      `zotero`.
- [ ] 3.3 Rodar o autoteste completo e commitar o bloco.

## 4. Garantia da independência

- [ ] 4.1 Caso dinâmico (grupo `configuracao`): contexto-base montado com a pasta de
      temporários do projeto apontando para pasta inexistente e com o registro das execuções
      do projeto adulterado em memória; exige o mesmo resultado dos cenários sintéticos e
      nenhum arquivo criado na pasta do projeto. Cenários "Pasta de temporários ausente",
      "Registro real alterado", "Execuções sintéticas" e "Metadados sintéticos".
- [ ] 4.2 Caso estático, no molde de `autoteste/registros.py`: varre `src/rsl/autoteste` e
      reprova `copia=True` no contexto-base, `le_copia`, `caminho("temporarios.…")` e
      `caminho("saidas.…")` sobre a configuração do projeto, `copytree` do cache real e
      leitura do registro das execuções do projeto, nomeando arquivo e linha. Cenário
      "Dependência reintroduzida".
- [ ] 4.3 Demonstrar que 4.1 e 4.2 reprovam: reintroduzir, uma por vez, a leitura do
      instantâneo real, a cópia do cache real e o registro real; rodar `--grupo` dos casos;
      registrar cada reprovação no corpo do commit e desfazer.
- [ ] 4.4 Rodar o autoteste completo, com `--tempo`, e commitar o bloco.

## Workflow follow-up

- Arquivar (sync da spec `interface-de-comando`, merge no `main`, exclusão do worktree e da
  branch). Depois, a change 14 pode rodar o autoteste completo; os casos novos dela usam o
  cenário sintético.
