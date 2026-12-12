# Tasks

Pré-condição: a change 12 (`12-escrita-no-contexto`) arquivada no `main`, com
`Contexto.grava` e `com_destino_em_memoria` disponíveis. Esta change não altera comportamento
observável (`skip_specs: true`). Em todo bloco, o autoteste aprova sem mudar as mensagens
esperadas.

## 1. Preparação

- [x] 1.1 Criar a branch `13-registro-como-modulo` e o worktree `../rsl-registro` a partir do
      `main`. Conferir que `Contexto.grava` existe e rodar o autoteste completo como linha de
      base.

## 2. O módulo `Registro`

- [x] 2.1 `src/rsl/busca/registro.py`: classe `Registro` com a interface do design D2.
      Construída a partir de `arquivos_das_bases` e de `le_texto`. `salva()` grava as bases
      alteradas por `ctx.grava`, com a troca por bloco de `grava_toml`, que passa a devolver o
      texto em vez de gravar. `Registro.le(ctx, bases)` é a leitura tolerante. Em
      `src/rsl/busca/__init__.py`, a `Busca` ganha a propriedade `registro`, lida uma vez.
      As funções antigas ficam por enquanto. Pronto quando `--grupo busca` aprova.
- [x] 2.2 Casos novos em `src/rsl/autoteste/busca.py`, sobre `com_fontes` e
      `com_destino_em_memoria`:
      - `registra` aloca o próximo `EXn`;
      - `salva` grava só a base alterada;
      - `marca` e `acrescenta_duplicata` aparecem na releitura;
      - a segunda `salva` na mesma execução é aceita.

      Demonstrar que o caso "só a base alterada" reprova quando `salva` grava todas, e desfazer.
      Pronto quando `--grupo busca` aprova.
- [x] 2.3 Rodar o autoteste completo e commitar o bloco.

## 3. Chamadores da busca

- [ ] 3.0 Reescrita adiantada da 5.1 (decisão do pesquisador em 2026-12-11, após BLOQUEIO do
      bloco 3): os casos que misturam caminho migrado e legado no mesmo `b` — `registro_por_base`
      (~4314), `registro_e_dedup` (~3196), o stub `plano_de_duplicatas` (~3138) e
      `_cenario_de_registro` — passam a montar o registro por `com_fontes` e
      `com_destino_em_memoria`, sem monkeypatch do registro. Pronto quando `--grupo busca`
      aprova; a 3.2 depende disto.
- [ ] 3.1 `src/rsl/busca/execucao.py`:
      - `importa_preparada` (~536) passa a usar `b.registro.por_identificador`, `registra`,
        `recalcula` e `salva`;
      - `registrada` (~526) passa a usar `por_identificador`;
      - o expurgo (~250) e o versionamento (~433) passam a usar `marca`, `recalcula` e `salva`;
      - removidos `_registro_ou_novo`, `_grava_registro` e `_entrada_do_registro` — os dois
        últimos só depois que a 3.2 deixa de importá-los (`deduplicacao.py` L27/L166).

      Pronto quando `--grupo busca` aprova.
- [ ] 3.2 `src/rsl/busca/deduplicacao.py` (`aplica` ~140, `_execucao` ~133, leitura ~218):
      usar `acrescenta_duplicata` e `salva` a cada movimento (design D3), sem importar nome
      privado. `src/rsl/busca/complemento.py` (~90) e `src/rsl/busca/recuperacao.py` (~57):
      usar `b.registro.consultas()`. Pronto quando `--grupo busca` aprova.
- [ ] 3.3 Rodar o autoteste completo e commitar o bloco.

## 4. Leitores fora da busca

- [ ] 4.1 `src/rsl/auditoria_corpus/contagem.py` (~190), `src/rsl/avaliacao/estado.py`
      (~123–140), `src/rsl/avaliacao/etapa.py` (~75) e `src/rsl/dados.py` (`_ids` ~30, ~205,
      `problemas_das_buscas` ~239, `conferir_dados` ~259, ~384): usar `Registro.le` ou
      `b.registro`, sem indexar `["bases"]`. Pronto quando `--grupo dados`, `--grupo corpus` e
      `--grupo busca` aprovam.
- [ ] 4.2 Rodar o autoteste completo e commitar o bloco.

## 5. Autoteste sem pastas temporárias nem monkeypatch do registro

- [ ] 5.1 `src/rsl/autoteste/busca.py`:
      - retirar os monkeypatches de `R.grava_toml` e `R.bases_a_gravar` (~4273–4323);
      - trocar `_registro_nas_pastas`, `_cenario_de_registro` e `_registro_do_projeto`
        (~2855–2890) por contextos com `com_fontes` e `com_destino_em_memoria`, onde o caso
        não prova a gravação em disco. A reescrita dos casos que misturam migrado e legado
        no mesmo `b` (`registro_por_base`, `registro_e_dedup`, stub `plano_de_duplicatas`)
        foi adiantada para a 3.0; aqui restam os pontos ainda não cobertos por ela.

      Fazer o mesmo nos pontos que indexam o dict em `autoteste/indicadores.py`, `dados.py` e
      `fontes.py`. Pronto quando os grupos `busca`, `indicadores` e `dados` aprovam com a
      mesma quantidade de casos ou mais.
- [ ] 5.2 `src/rsl/busca/registro.py`: remover `bases_a_gravar`, `grava_registro`,
      `le_registro_agregado` e `agrega_registro`, e tirar `le_registro` da interface. Antes,
      `grep -rn` sem uso em `src/rsl`. Pronto quando o autoteste completo aprova.
- [ ] 5.3 Rodar o autoteste completo e commitar o bloco.

## Workflow follow-up

- Sem delta de spec, não há verificação. Arquivar conforme o `OPENCODE.md`, "Git das changes".
