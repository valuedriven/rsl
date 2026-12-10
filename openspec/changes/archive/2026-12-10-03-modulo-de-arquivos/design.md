# Design

## Contexto

Situação verificada em 2026-12-10, no `main` em `2ee969b`. A change 03 se aplica depois do
arquivamento da 02; onde este texto cita `procedimentos.py`, o código estará em
`src/rsl/adaptadores/`.

- **Escrita atômica em quatro implementações:** `geracao.grava_atomico` (temporário no mesmo
  diretório e `os.replace`, preservando o modo), `busca/sensibilidade.py` (a mesma coisa à
  mão), `integracoes/zotero/copia.py` (duas vezes) e `termos/registro.grava_varios` (tudo ou
  nada entre vários arquivos, com restauração).
- **Escrita não atômica:** os CSV de `busca/derivacao`, `anatomia`, `fidelidade`,
  `simulacao` e `sensibilidade` (`utf-8-sig`), `busca/registro_toml`, `termos/manifesto`, o
  cache de respostas de `integracoes/metadados` e a pasta de `base iniciar`.
- **Leitura TOML:** `memo.le_toml` guarda o parse por texto; `config.py`, `sondagens.py`,
  `geracao.py`, `sincronia.py`, `busca/registro_toml`, `busca/sensibilidade`,
  `busca/execucao` e `termos/{migracao,registro,quadro}` chamam `tomllib` direto. Parte disso
  é parse de fragmento ou conferência de texto recém-gerado, não leitura de arquivo.
- **`toml_texto.py`** (98 linhas) serializa dado em TOML; **`toml_edicao.py`** (236) troca um
  valor no lugar preservando o resto do texto. Importadores: `procedimentos`,
  `busca/registro_toml`, `geracao`, `termos/quadro`.
- **`memo.py`** tem duas coisas distintas: `Memo` e `digest` (cache de cálculo por conteúdo,
  usado por `contexto`, `cobertura`, `derivado`, `busca/indicadores`) e `le_toml` (I/O).
- **`RAIZ`** (`config.py`) é usado fora de `config.py` em 14 módulos de produção e 6 do
  autoteste; `autoteste/entidades.py` troca `C.RAIZ` globalmente. `relativo()` (25
  importadores) também resolve contra `RAIZ`.
- **`achados._arquivo`** chama `config.carrega()` dentro de um formatador de mensagem.
- `marcador.py` já foi absorvido pela 01 (`integracoes/zotero/copia.py`).

## Objetivos

- Um pacote `src/rsl/arquivos/` que é o único lugar do código que grava arquivo ou chama
  `tomllib`.
- Uma única implementação de escrita atômica, simples e tudo ou nada.
- A raiz do projeto vem da `Configuracao`; nenhum módulo fora de `config.py` importa `RAIZ`.

Fora dos objetivos: mudar o texto gravado (bytes idênticos, inclusive a codificação
`utf-8-sig` dos CSV e o modo do arquivo); leitura de texto simples (`read_text`), que não
passa pelo pacote.

## Decisões

1. **Interface.** `src/rsl/arquivos/__init__.py` expõe `le_toml` (com o cache atual por texto),
   `grava` (atômica, com `encoding` e `newline` como hoje), `grava_varios` (tudo ou nada),
   `grava_pasta` (uma pasta com os seus arquivos, criada de uma vez) e `temporaria` (pasta de
   trabalho que some ao fim), a serialização de `toml_texto` e a edição no lugar de
   `toml_edicao` (`troca`, `confere`, `EdicaoImpossivel`). `toml_texto.py` e `toml_edicao.py`
   viram internos do pacote. Sem reexportação nos nomes antigos. O `base iniciar` mantém o
   `_toml_texto` local: o `literal` do pacote escreve a forma multilinha `'''…'''`, e a forma
   entre aspas preserva o texto dos arquivos iniciais.

2. **`memo.py` fica, sem `le_toml`.** `Memo` e `digest` são cache de cálculo, não I/O; levá-los
   para `arquivos` juntaria dois papéis. A proposta lista `memo` entre os módulos absorvidos:
   o que se absorve é só o `le_toml`.

3. **Toda gravação passa a ser atômica.** Os CSV montam o texto em memória e chamam `grava`
   com `utf-8-sig`; `registro_toml`, `manifesto` e o cache de metadados chamam `grava` (ou
   `grava_varios`, onde hoje já é tudo ou nada); `base iniciar` usa `grava_pasta`, que monta a
   pasta ao lado e a renomeia, de modo que ela não exista pela metade; `busca/copias` usa
   `temporaria` para a cópia intermediária. Na execução que dá certo os bytes são os mesmos;
   só muda o que sobra quando a gravação falha no meio (o arquivo anterior intacto, em vez de
   truncado).

   *Alternativa descartada:* manter as escritas não atômicas. Deixaria dois jeitos de
   gravar e impediria a conferência da decisão 6.

4. **Raiz pela `Configuracao`.** `Configuracao` ganha `raiz` (padrão: a raiz do repositório)
   e os caminhos derivados passam por ela (`cfg.raiz / ...`, `cfg.relativo(...)`). `RAIZ`
   continua definido em `config.py` como padrão de `raiz`. O `relativo()` de módulo continua
   existindo para quem não tem configuração, resolvendo contra o padrão; quem tem `ctx` passa
   a usar `ctx.config.relativo`. `autoteste/entidades` constrói `Configuracao(raiz=...)` em vez
   de trocar `C.RAIZ`. Decide-se no apply, caso a caso, se cada um dos 25 importadores de
   `relativo` tem a configuração à mão. Módulos sem `Configuracao` continuam no padrão:
   `relativo()` importado de `config` e, em dois valores fixos, `config.RAIZ` como raiz padrão
   (`ARQUIVO_CHAVE` de `integracoes/zotero/cliente` e o default de `coerencia._ignorados`);
   nenhum deles importa o nome `RAIZ`.

5. **`achados` recebe a pasta do chamador.** O formatador deixa de carregar o `config.toml`;
   quem monta a mensagem passa `cfg.busca(sigla)` (ou a `Configuracao`).

6. **Garantia por construção.** Conferência do autoteste: fora de `src/rsl/arquivos/` e de
   `src/rsl/autoteste/`, reprova `import tomllib`, `tempfile`, `os.replace`, `write_text`,
   `write_bytes` e `open(..., "w"|"a")`; fora de `config.py` e do autoteste, reprova import de
   `RAIZ`. Demonstrada reprovando com um módulo sintético de cada tipo.

7. **Falha simulada de gravação.** Os casos do autoteste que trocam `geracao.os.replace` para
   simular falha no meio passam a trocar o do pacote `arquivos`: não há entrada que produza
   essa falha, e criar um seam de produção só para o teste não compensa. É a única troca de
   I/O que fica.

## Riscos

- **Byte diferente na gravação** (fim de linha, BOM, modo do arquivo) ao trocar `open("w")`
  por `grava`. Mitigação: `grava` recebe `encoding` e `newline` explícitos; antes e depois,
  os CSV de `registros derivar`, `anatomia` e `sensibilidade` comparados por `cmp` sobre a
  mesma entrada (cópia, sem rede) e `git diff` vazio nos artefatos regenerados.
- **Cache de `le_toml` mascarando releitura** onde hoje `tomllib.loads` lê o arquivo de
  novo depois de gravar. O cache é por texto, não por caminho: texto novo, parse novo. Nada a
  mitigar além do autoteste.
- **Colisão com a 02**, que move `procedimentos.py`. Mitigação: aplicar a 03 só com a 02
  arquivada (`git merge main` no início do apply).
