# Tasks

## 1. Preparação

- [x] 1.1 Conferido que a 04 está arquivada no `main`; branch `05-auditoria-do-corpus` e
      worktree `../rsl-auditoria`, a partir do `main` (`OPENCODE.md`, "Git das changes");
      `autoteste executar` aprovado como linha de base e saídas de referência guardadas em
      `tmp/`: `dados validar`, `documentos validar`, `pendencias mostrar` e os relatórios de
      indicadores e de cobertura de todas as bases (só leitura, sem `--gravar`)

## 2. Registro na pasta da base

- [x] 2.1 `execucoes.toml` declarado na forma da pasta da base (`adaptadores/esquema.py`),
      opcional e com `[[execucoes]]` como única tabela; leitura agregada e gravação por base
      (design, decisão 2) sobre a troca por bloco existente; `execucoes importar`,
      deduplicação e expurgo gravando só a base afetada; casos de autoteste da spec
      `registro-das-execucoes` (esquema fechado, gravação só na base afetada, duplicata entre
      bases) e da `pasta-de-busca-por-base` (arquivo opcional, tabela no arquivo errado),
      cada conferência nova demonstrada reprovando com ela desligada; autoteste aprovado
- [x] 2.2 `[execucao] registro` nas chaves retiradas da configuração, com mensagem que nomeia
      o `execucoes.toml`; recusa do JSON retirada; caso do registro central esquecido no
      autoteste; autoteste aprovado
- [x] 2.3 `scripts/migra_registro_por_base.py` na change (design, decisão 4), com a
      conferência de igualdade; rodado numa cópia do projeto em `tmp/`, conferência aprovada

## 3. Mapeamento e contagens PRISMA

- [x] 3.1 Leitura de chaves de itens por etiqueta no cliente do Zotero (design, decisão 8) e
      no Zotero sintético do autoteste, nas duas vias
- [x] 3.2 `[execucao] mapeamento_zotero` e `[execucao] instantaneo_prisma` na configuração,
      com esquema na gramática e conferência por `dados validar` (spec `fluxograma-prisma`,
      mapeamento e instantâneo); arquivos ausentes aceitos
- [x] 3.3 `corpus contar` com `--json`, `--gravar` e `--instantaneo`; casos de autoteste da
      spec `fluxograma-prisma`, cada conferência demonstrada reprovando com ela desligada;
      autoteste aprovado

## 4. Specs, documentação e projeto

- [x] 4.1 Deltas MODIFIED das specs que citam `[execucao] registro` (design, decisão 10), sem
      renomear cenário; `openspec validate 05-auditoria-do-corpus --strict` aprovado
- [x] 4.2 `README.md`, guia e skills que citam o registro (hoje `executar-busca`,
      `avaliar-busca`, `elaborar-expressoes-de-busca`) apontando a pasta da base;
      `filtrar-estudos` e `redigir-relatorio` citando o mapeamento e `corpus contar`; comentários do `config.toml`; `catalogo gerar --gravar`; `grep` sem
      `[execucao] registro` nem `registro_coleta` nas fontes editadas (README, guia, skills,
      `config.toml` e escopo), com as exceções declaradas: `tmp/` (gitignored),
      `gestao/pendencias.json` (origem histórica da PD31, que não se reescreve), os literais
      de teste que provam a recusa (`autoteste/configuracao.py` e `dados.py`) e as specs
      principais cobertas por delta, que o sync do arquivamento atualiza
- [x] 4.3 Migração do registro real pelo script da 2.3 e `[execucao] registro` retirado do
      `config.toml`; `dados validar` e `documentos validar` aprovados; saídas de referência da
      1.1 sem diferença, salvo o caminho do registro; `corpus contar` exibe a identificação e
      as etapas como não mapeadas. A comparação foi repetida com `--copia` nas duas pontas
      (`tmp/ref01_*` × `tmp/pos-migracao-copia-*`), para isolar a migração da linha de
      sementes; as diferenças restantes são as previstas no esquema (`execucoes.toml`,
      `mapeamento_zotero` e `instantaneo_prisma`)

## Workflow follow-up

- Arquivar conforme `OPENCODE.md`, "Git das changes": merge do `main` na branch, autoteste,
  sync e archive, merge `--no-ff` no `main`, remoção do worktree e `git branch -d`.
- Criar o `mapeamento_zotero.toml` quando a primeira etapa existir no Zotero (pesquisador).
