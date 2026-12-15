# Tasks

Sem design.md: sem mudança arquitetural nem dependência nova (a normalização já existe em
`dominio/comum.normaliza`). O identificador gravado das execuções não é recalculado por nenhum
comando (só `busca/execucao.py:476`, na importação), por isso não muda.

## 1. Chave de deduplicação com a normalização única

- [x] 1.1 `src/rsl/busca/registro.py`, `chave_dedup` (linha ~800): o DOI passa por `dominio.comum.normaliza`; a chave por título fica como está. Retirar o alias `busca/anatomia.py` `normaliza_doi` em favor de `dominio.comum.normaliza`. Pronto quando `grep -rn 'strip().lower()' src/rsl/busca/registro.py` não acha a regra antiga da chave.
- [x] 1.2 `src/rsl/autoteste/busca.py` (`--grupo busca`): casos do delta `controle-de-duplicatas` (com e sem prefixo, `doi:`, semente) e a prova com a normalização desligada (`_desligada`). Conferir que os casos de `identificador_execucao` (linha ~2391) continuam passando.
- [x] 1.3 Rodar `python3 -m rsl projeto validar --autoteste` e commitar o bloco.

## 2. Efeito no projeto real (passo do pesquisador)

- [ ] 2.1 Com o cache das execuções recomposto (`buscas obter`, que lê o Zotero), rodar `corpus deduplicar` e `indicadores gerar` sem `--gravar`, no `main` e no worktree, e comparar duplicatas e indicadores. Relatar a diferença e quantos DOIs das exportações têm prefixo; havendo diferença, a regeneração das saídas é decisão do pesquisador.

## Workflow follow-up

- Arquivamento conforme `OPENCODE.md`, "Git das changes": merge no `main`, exclusão do worktree e da branch.
