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

- [x] 3.1 Rodar `python3 -m rsl conferencia sensibilidade brapci`, `eric`, `scopus` e `wos` e
  conferir que os 4 TOMLs trazem o link em todas as entradas de `[[amostra]]` e que as 53
  classificações da scopus mantêm `elegivel`, `facetas` e `nota`. Verificar com `git diff --
  analise/sensibilidade_*.toml`: só as linhas de `resumo` e o cabeçalho mudam.
  **FEITA (2026-12-05):** os 4 TOMLs foram regravados com o link em toda `[[amostra]]` e
  sem `resumo` em `[[fora_da_amostra]]` (brapci 62, eric 55, scopus 51, wos 51). Na scopus,
  a amostra nova ficou com 51 entradas, 37 classificações foram para `[[fora_da_amostra]]` e
  16 chaves classificadas saíram da perda e foram descartadas, com os valores relatados pelo
  comando e preservados no HEAD (decisão do pesquisador: aceitar a amostra nova).
- [ ] 3.2 Rodar `python3 -m rsl dados conferir` e `python3 -m rsl conferencia simular scopus`
  para confirmar que o link não quebra a leitura nem a simulação. Verificar: ambos terminam
  com OK.
  **PARCIAL:** `dados conferir` sai OK. `conferencia simular scopus` lê o arquivo e o link,
  mas sai DADOS porque a amostra nova tem 0 de 51 entradas classificadas; o erro é de
  classificação pendente, não de leitura do link.
  **DECISÃO (2026-12-05):** o pesquisador reclassifica as 51 entradas da amostra; depois,
  rodar `python3 -m rsl conferencia simular scopus` para fechar a tarefa.

## 4. Verificação integrada

- [x] 4.1 Rodar `python3 -m rsl projeto autoteste` e `openspec validate
  resumo-da-sensibilidade-como-link --strict` e conferir que `validate` passa com código 0 e
  que o autoteste não tem falha, aceitando PARCIAL pelos casos não executáveis no estado dos
  dados.
  **FEITA (2026-12-05):** `openspec validate --strict` passa (0); o autoteste executou os
  casos com o resultado esperado e saiu 6 PARCIAL pelos 9 casos não executados que dependem
  do estado dos dados e não do código desta change. Decisão do pesquisador: aceitar PARCIAL
  como aprovado, porque não há falha.

## Workflow follow-up

- Arquivar a change depois da revisão do projeto.
