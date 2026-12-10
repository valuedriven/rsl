## 1. Preparação

- [ ] 1.1 Conferido que a 02 está arquivada no `main`; branch `03-modulo-de-arquivos` e
      worktree `../rsl-arquivos`, a partir do `main` (`OPENCODE.md`, "Git das changes");
      `autoteste executar` aprovado como linha de base e saídas de referência de `documentos
      validar`, `dados validar`, `base gerar --copia` (sem `--gravar`) e `projeto mostrar --copia`
      guardadas em `tmp/`, com os CSV de `registros derivar` gerados da cópia local

## 2. Pacote de arquivos

- [ ] 2.1 `src/rsl/arquivos/` com `le_toml`, `grava`, `grava_varios`, serialização e edição
      TOML (decisão 1); `toml_texto.py` e `toml_edicao.py` absorvidos; `le_toml` fora de
      `memo.py` (decisão 2); importadores atualizados sem reexportação
- [ ] 2.2 As quatro escritas atômicas (`geracao`, `sensibilidade`, `zotero/copia`,
      `termos/registro`) substituídas por `grava`/`grava_varios`; demais gravações e CSV pelo
      pacote (decisão 3); `tomllib` só no pacote; falha simulada do autoteste trocando o
      `os.replace` do pacote (decisão 7)
- [ ] 2.3 Autoteste aprovado; CSV e artefatos regenerados idênticos aos da 1.1 (`cmp`)

## 3. Raiz pela configuração

- [ ] 3.1 `Configuracao.raiz` e `Configuracao.relativo`; módulos de produção sem import de
      `RAIZ` (decisão 4); `autoteste/entidades` com `Configuracao(raiz=...)` em vez de trocar
      `C.RAIZ`
- [ ] 3.2 `achados` sem `config.carrega()`, com a pasta vinda do chamador (decisão 5)
- [ ] 3.3 Autoteste aprovado

## 4. Conferência por construção

- [ ] 4.1 Conferência da decisão 6 no autoteste, demonstrada reprovando com um módulo
      sintético para cada proibição (gravação, `tomllib`, `RAIZ`); autoteste aprovado

## 5. Encerramento

- [ ] 5.1 Saídas de referência da 1.1 idênticas; `documentos validar` e `dados validar`
      aprovados; `base gerar`, `protocolo gerar` e `strings gerar` com `--copia --gravar` e
      `catalogo gerar --gravar` no worktree sem diferença no `git diff`
