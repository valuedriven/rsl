# Tasks

Executada antes das changes 12→13→14, cuja linha de base depende desta no `main` (sequência por
nomes: 15 → 12 → 13 → 14). Sem pré-condição.

## 1. Preparação

- [x] 1.1 Criar a branch `15-conferencia-sem-exigir-cache` e o worktree `../rsl-cache` a partir
      do `main` (`OPENCODE.md`, "Git das changes"), trazendo de `main` o cache de `tmp/`
      (gitignored), como o worktree da change 12 o fez, para a linha de base valer. Rodar o
      autoteste completo e anotar como linha de base: a única falha esperada é `[dados]
      conferências dos arquivos alimentados` (exportação das vencidas ausente do cache), que
      esta change resolve.

## 2. Conferência sem exigir o cache

- [x] 2.1 `src/rsl/busca/registro.py`, `problemas_registro`: retirar a exigência de
      `exportacao(...).exists()` (linhas ~822–826) e o trecho do comentário que a anuncia
      (~804–805). `identificador` e `colecao_zotero` continuam obrigatórios para a execução não
      vazia (design D1). Pronto quando `--grupo dados` aprova.
- [x] 2.2 Ajustar os casos do autoteste que esperavam a conferência reprovar por cache ausente
      (design D3):
      - `src/rsl/autoteste/dados.py` (~277–278): "exportação ausente do cache" vira aceita;
      - `src/rsl/autoteste/busca.py`, `exportacao_do_cache` (~2269–2278): `dados validar` não
        lista mais a execução nem a obtenção `OBTER_DO_ZOTERO`; `derivar` e `sensibilidade`
        seguem saindo DADOS com a obtenção (controle da leitura).

      Demonstrar que os dois casos reprovam quando a exigência é reintroduzida em
      `problemas_registro`, e desfazer. Pronto quando `--grupo dados` e `--grupo busca` aprovam.
- [x] 2.3 Rodar o autoteste completo e commitar o bloco.

## 3. Índice das specs

- [ ] 3.1 `openspec/specs/INDEX.md`: atualizar a linha de `registro-das-execucoes` com as
      contagens medidas no arquivo da spec depois da sincronização. Pronto quando
      `openspec validate 15-conferencia-sem-exigir-cache --strict` aprova.
- [ ] 3.2 Commitar o bloco.

## Workflow follow-up

- Verificar com o `verificador-de-change` e depois arquivar conforme o `OPENCODE.md`, "Git das
  changes": merge no `main`, exclusão do worktree e da branch.
