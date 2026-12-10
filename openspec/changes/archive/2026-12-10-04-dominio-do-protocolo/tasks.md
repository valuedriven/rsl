## 1. Preparação

- [x] 1.1 Conferido que a 03 está arquivada no `main`; branch `04-dominio-do-protocolo` e
      worktree `../rsl-dominio`, a partir do `main` (`OPENCODE.md`, "Git das changes");
      `autoteste executar` aprovado como linha de base e saídas de referência guardadas em
      `tmp/`: `gramatica mostrar`, `documentos validar`, `dados validar`, `protocolo gerar
      --copia` e `base gerar --copia` (sem `--gravar`, todas as bases), `projeto mostrar --copia`

## 2. Arcabouço e retirada do Markdown

- [x] 2.1 `src/rsl/dominio/esquema.py` e `comum.py` (decisão 1); `gramatica.py` passa a
      importá-los, sem mudar a ordem de `ELEMENTOS`
- [x] 2.2 Leitor Markdown retirado (decisão 5): `leitura.analisa` e os seus leitores,
      `Contexto.com_texto`, `em_markdown`, `texto`, declarações Markdown do protocolo e
      funções de `markdown.py` sem chamador; títulos citados pelo procedimento como
      constantes; autoteste aprovado e `gramatica mostrar` idêntico à 1.1 (`cmp`)

## 3. Formas não protocolares para os donos

- [x] 3.1 Pasta da base, sondagens, capacidades, esqueleto, texto fixo e modelos em
      `adaptadores/esquema.py`, com o que `sondagens`, `dados` e `busca` usam exposto por
      `adaptadores/__init__`; avaliação em `avaliacao/esquema.py`; registro de consultas no
      pacote `termos`; guia em `catalogo.py` (decisão 3)
- [x] 3.2 `src/rsl/contrato.py` montando o contrato dos donos (decisão 4);
      `relatorio.cmd_gramatica` e autoteste de gramática por ele; autoteste aprovado, conferência
      de import da 02 aprovada e `gramatica mostrar` idêntico à 1.1

## 4. Entidades do protocolo

- [x] 4.1 Os módulos de entidade de `dominio/` (decisão 1), cada um com as declarações do seu
      arquivo e os leitores de `protocolo_toml.py` e do que resta de `leitura.py`; `flexao.py`,
      `doi.py` e `busca/composicao.py` absorvidos; `dominio.carrega` e
      `dominio.sementes_do_arquivo` (decisão 2), com `Contexto.protocolo()` chamando `carrega`
- [x] 4.2 `gramatica.py`, `leitura.py`, `protocolo_toml.py` retirados sem reexportação;
      consumidores de produção e autoteste importando o módulo da entidade; nenhum import
      tardio por ciclo novo; autoteste aprovado e `gramatica mostrar` idêntico à 1.1
- [x] 4.3 Docstrings e comentários que citam `gramatica.py`, `leitura.py` ou
      `protocolo_toml.py` apontando o dono novo; o mesmo em `README.md`, skills e documentação
      técnica (`grep` sem ocorrência fora de `openspec/changes/archive/`)

## 5. Conferência por construção

- [x] 5.1 Conferências da decisão 6 no autoteste (domínio sem import das camadas de cima;
      todo elemento em grupo exibido), cada uma demonstrada reprovando com um módulo sintético;
      autoteste aprovado (2781 casos)

## 6. Encerramento

- [x] 6.1 Saídas de referência da 1.1 idênticas, salvo a frase corrigida do contrato (decisão
      5); `documentos validar` e `dados validar` aprovados; `protocolo gerar`, `base gerar` e
      `strings gerar` com `--copia --gravar` e `catalogo gerar --gravar` no worktree sem
      diferença no `git diff`
