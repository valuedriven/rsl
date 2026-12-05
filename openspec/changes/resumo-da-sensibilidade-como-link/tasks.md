# Tasks

## 1. Campo `resumo` como link

- [x] 1.1 Em `src/rsl/busca/sensibilidade.py`, gravar `resumo` como o caminho relativo de
  `[saidas] leitura_sensibilidade` da base em toda entrada de `[[amostra]]`, inclusive
  classificada, mantê-lo ausente de `[[fora_da_amostra]]` e remover `confere_resumo`,
  `chaves_com_resumo` e a recusa correspondente. Verificar no caso de autoteste de 1.3 que o
  arquivo gravado traz o link em todas as entradas e que `fora_da_amostra` segue sem ele.
- [x] 1.2 Gravar a visão de leitura antes do TOML e fazer `texto_sensibilidade` receber o
  link, para que falha na visão não deixe link morto. Verificar com `python3 -m rsl conferencia
  sensibilidade <base>` que `tmp/leitura_sensibilidade_<base>.md` existe antes de o TOML ser
  regravado.
- [x] 1.3 Atualizar `src/rsl/autoteste/busca.py`: remover os casos de recusa e de omissão do
  `resumo` e provar o link nas entradas classificadas e não classificadas, ajustando as
  chamadas de `texto_sensibilidade`. Verificar com `python3 -m rsl projeto autoteste`: o grupo
  da sensibilidade passa.
- [x] 1.4 Atualizar o cabeçalho de `src/rsl/busca/sensibilidade.py`, o comentário de
  `[analise] sensibilidade` e o de `[saidas] leitura_sensibilidade` no `config.toml` para
  descrever o link e a ausência de remoção. Verificar com `grep -n "O resumo só fica"
  config.toml src/rsl/busca/sensibilidade.py` que a orientação antiga não aparece.

## 2. Remoção da cobrança do resumo

- [x] 2.1 Remover `dados conferir --indice`, `problemas_indice` e `_blob_no_indice`, a flag e a
  ajuda em `src/rsl/__main__.py`, e os imports órfãos (`subprocess` e `tomllib`) de
  `src/rsl/dados.py`. Verificar: `python3 -m rsl dados conferir --indice` sai com USO e
  `python3 -m rsl dados conferir` segue saindo OK.
- [x] 2.2 Remover `.githooks/` e o caso `indice_sensibilidade` de `src/rsl/autoteste/dados.py`,
  tirando-o de `casos`, junto dos imports órfãos. Verificar: `test ! -d .githooks` e
  `python3 -m rsl projeto autoteste` passa sem o caso.
- [x] 2.3 Atualizar `README.md` (seção "Gancho de pre-commit"), a skill
  `.agents/skills/avaliar-busca/SKILL.md`, `docs/procedimentos.md` e `docs/glossario.toml`
  onde mandam apagar o `resumo` ou ativar o gancho. Verificar: `grep -rn -E
  "githooks|--indice|apague o resumo|core\.hooksPath" README.md docs .agents src config.toml`
  não encontra ocorrência fora dos arquivos da change.

## 3. Migração dos arquivos versionados

- [ ] 3.1 Rodar `python3 -m rsl conferencia sensibilidade brapci`, `eric`, `scopus` e `wos` e
  conferir que os 4 TOMLs trazem o link em todas as entradas de `[[amostra]]` e que as 53
  classificações da scopus mantêm `elegivel`, `facetas` e `nota`. Verificar com `git diff --
  analise/sensibilidade_*.toml`: só as linhas de `resumo` e o cabeçalho mudam.
  **BLOQUEADA (2026-12-05):** a regravação foi executada e revertida. Com o código corrente,
  a amostra da scopus mudou de 53 para 51 entradas: 37 classificações foram para
  `[[fora_da_amostra]]` e 16 sairiam do arquivo, apesar de a perda ter mudado por causa das
  alterações concorrentes (leitura/execuções), não desta change. `analise/` foi restaurado ao
  HEAD; decidir com o pesquisador quando a árvore estiver estável.
- [ ] 3.2 Rodar `python3 -m rsl dados conferir` e `python3 -m rsl conferencia simular scopus`
  para confirmar que o link não quebra a leitura nem a simulação. Verificar: ambos terminam
  com OK.
  **NÃO EXECUTADA:** depende de 3.1 e do estado estável da árvore.

## 4. Verificação integrada

- [ ] 4.1 Rodar `python3 -m rsl projeto autoteste` e `openspec validate
  resumo-da-sensibilidade-como-link --strict` e conferir que ambos passam com código de saída
  0.
  **PARCIAL:** `openspec validate` passa (0); o autoteste não tem falha (1808 casos com o
  resultado esperado), mas sai 6 PARCIAL por 9 casos não executados que dependem do estado dos
  dados e não do código desta change.

## Workflow follow-up

- Arquivar a change depois da revisão do projeto.
