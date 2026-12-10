# Design

## Contexto

Situação verificada em 2026-12-10, no `main` em `1efb7de` (02 arquivada). A 04 se aplica
depois do arquivamento da 03: `le_toml` e a gravação já estarão em `src/rsl/arquivos/`.

- **`gramatica.py` (2308 linhas) tem oito donos.** Arcabouço de elementos (`Elemento` e
  subclasses, registro global `ELEMENTOS`, níveis de exigência, `valida_esquema`, trazido pela
  02), protocolo em Markdown (`Secao`, `Tabela`, `Marcador`…, ≈400–700), arquivo de sementes
  (`TabelaToml`/`CampoToml`), pasta da base e sondagens (`TabelaFonte`/`CampoFonte`,
  capacidades, esqueleto, texto fixo e modelos de `base iniciar`, ≈750–1575 e o fim),
  arquivo de termos, registro de consultas, avaliação, guia (`forma_guia`, marcas do catálogo)
  e os oito arquivos TOML do protocolo (≈1827–2095). `contrato()` monta `gramatica mostrar`
  agrupando `ELEMENTOS` por documento, na ordem de declaração.
- **Dois leitores do protocolo.** `protocolo_toml.analisa` lê os oito arquivos e reusa de
  `leitura.py` os auxiliares (`_estrutural`, `ancoras`, `recorte`, `sementes`, `junta_zotero`,
  `papeis`, `distribuicao`). `leitura.analisa` é o leitor Markdown: `Contexto.protocolo()` só o
  escolhe com `com_texto`, que não tem chamador.
- **Consumidores de `leitura.py`** importam `LINHAS`, `lingua_nativa`, `endereco`,
  `instrumentos_do_termo`, `referencia`, `autoria_exibida`, `confere_referencia_curta`,
  `sem_repeticao`, `sementes_do_arquivo` (geração, coerência, cobertura, relatório, sincronia,
  adaptadores, autoteste).
- **`G.X` fora de `gramatica.py`:** os maiores são `leitura` (252), `adaptadores/pasta` (158),
  `autoteste/procedimentos` (155), `protocolo_toml` (128). Fora dos adaptadores, `sondagens`,
  `dados` e `busca/*` usam elementos da pasta da base (`T_RES_SONDAGEM`, `T_SONDAGENS`,
  `T_PROSA`), e a 02 proíbe importar submódulo de `adaptadores` de fora do pacote.
- `flexao.py` (434), `busca/composicao.py` (92, álgebra das expressões) e `doi.py` são do
  protocolo e não dependem de base.

## Objetivos

- Cada arquivo do protocolo tem um módulo dono com esquema, leitura e regras.
- Cada forma não protocolar fica com o pacote que a lê.
- `gramatica mostrar` idêntico à 1.1, salvo a frase que ainda dizia que o leitor Markdown
  permanecia: corrigida na 4.3, com a referência regenerada.

Fora dos objetivos: mudar a estrutura devolvida pela carga (o `dict` de hoje) e unificar
`TabelaToml`/`CampoToml` com `TabelaFonte`/`CampoFonte` (dois arcabouços de esquema TOML que
coexistem hoje; unificá-los muda mensagens).

## Decisões

1. **Pacote `src/rsl/dominio/`.**

   | Módulo | Recebe |
   | --- | --- |
   | `esquema.py` | arcabouço de elementos, `ELEMENTOS`, níveis, `valida_esquema`, `A_DEFINIR`, `PROSA`, `CAMPOS_DE_IDENTIFICACAO`; importa só `re` |
   | `comum.py` | `numeracao`, `percentual`, `sem_repeticao`, `_parametro`, `_estrutural` |
   | `questoes.py` | questões, facetas, âncoras |
   | `controle_terminologico.py` | quadro, instrumentos, marcador sem equivalente, `LINHAS`, `lingua_nativa`, `endereco`, `instrumentos_do_termo` |
   | `expressoes.py` | strings, expressões, papéis, parâmetros de qualidade, trechos de prosa; a álgebra de `busca/composicao.py` |
   | `criterios.py`, `revocacao.py`, `fontes.py`, `procedimentos.py`, `instrumentos.py` | o arquivo `[protocolo]` homônimo |
   | `sementes.py` | arquivo de sementes, junção com a cópia do Zotero, referência curta, autoria, distribuição; `doi.py` |
   | `termos.py` | arquivo de termos; `flexao.py` |
   | `__init__.py` | a interface (decisão 2) |

   Cada módulo declara os seus elementos na ordem em que hoje estão em `gramatica.py`.
   Consumidores importam o módulo da entidade (`dominio.criterios`), que é o seam: a entidade
   é a unidade de mudança. `gramatica.py`, `leitura.py`, `protocolo_toml.py`, `flexao.py`,
   `doi.py` e `busca/composicao.py` deixam de existir, sem reexportação. O corte fino entre
   módulos se confirma no apply; a regra é um arquivo do protocolo, um dono.

2. **Interface de carga.** `dominio.carrega(ctx)` devolve o `dict` de `protocolo_toml.analisa`
   e `dominio.sementes_do_arquivo(ctx)` o de hoje; `Contexto.protocolo()` chama `carrega`.

   *Alternativa descartada:* objeto tipado por entidade. Reescreve todos os consumidores do
   `dict` numa refatoração que já move ~4,7 mil linhas; fica para change própria se houver
   ganho.

3. **Formas não protocolares com o seu dono.** Pasta da base, sondagens, capacidades,
   esqueleto, texto fixo e modelos de `base iniciar` → `adaptadores/esquema.py`, com o que
   `sondagens`, `dados` e `busca` usam exposto por `adaptadores/__init__` (respeita a
   conferência de import da 02). Avaliação → `avaliacao/esquema.py`. Registro de consultas →
   pacote `termos`. Guia e marcas do catálogo → `catalogo.py`. Constantes de papel da expressão
   (`PAPEL_EXECUTADA`, `PAPEL_CONTROLE`) → `dominio/expressoes.py`.

4. **Contrato montado pelos donos.** `src/rsl/contrato.py` importa os donos numa lista fixa e
   monta o texto com a lógica de `contrato()`; `relatorio.cmd_gramatica` o chama. A lista
   fixa garante que todo elemento esteja registrado antes de `gramatica mostrar` e do
   autoteste de gramática, que passam a importar `contrato` em vez de `gramatica`. Fica fora de
   `dominio` para que o domínio não importe `adaptadores` (decisão 6).

5. **Leitor Markdown retirado** (decisão do pesquisador em 2026-12-10): `leitura.analisa` e
   os seus leitores, `Contexto.com_texto`, `em_markdown`, `texto` e as declarações Markdown do
   protocolo **sem consumidor**. As declarações que os leitores TOML usam como forma (seção,
   tabela, identificador, frase-padrão, domínio, rótulo de linha, marcador e trecho)
   permanecem, com `documento = "protocolo"`, fora do contrato: não são fonte configurável. Os
   títulos que o procedimento gerado ainda cita (por exemplo o da subseção de objetivos) viram
   constantes de texto em `adaptadores/esquema.py`. Funções de `markdown.py` sem chamador
   depois disso saem; as que servem ao guia e à normalização ficam. Reverte a decisão 4 de
   `decomposicao-do-protocolo`: a migração terminou.

6. **Garantia por construção.** Conferência do autoteste
   (`autoteste/dominio_do_protocolo.py`): módulo de `src/rsl/dominio/` que importe
   `adaptadores`, `busca`, `termos`, `avaliacao`, `contexto`, `contrato` ou `__main__` reprova
   (o domínio é a camada de baixo); e todo elemento de `ELEMENTOS` depois de importar
   `contrato` pertence a um grupo exibido. A segunda conferência exclui as declarações da
   forma Markdown retirada (`documento == "protocolo"`, decisão 5), que não são contrato.
   Demonstrada reprovando com um módulo sintético de cada camada de cima e com um elemento
   sintético fora do grupo. A ausência de `gramatica`/`leitura` dispensa conferência: o import
   falha.

## Riscos

- **Ordem de `ELEMENTOS` alterada** muda a ordem de `gramatica mostrar` dentro de um grupo.
  Mitigação: cada documento vai inteiro para um dono, na ordem de declaração;
  `T_FORMAS_DA_BASE`, hoje no fim, fica no fim de `adaptadores/esquema.py`; `gramatica
  mostrar` comparado por `cmp` com a saída de referência a cada bloco.
- **Ciclo de import** entre `dominio` e `adaptadores` (os adaptadores leem `LINHAS` e
  facetas). Mitigação: a decisão 6 fixa a direção; imports tardios por ciclo não entram.
- **Comportamento alterado** na movimentação. Mitigação: autoteste por bloco; saídas de
  referência antes e depois (ver tarefas); `git diff` vazio nos artefatos regenerados.
- **Elemento Markdown ainda citado** por mensagem ou autoteste: o import falha ou a
  demonstração reprova, o que é o sinal certo; corrigir o alvo, nunca afrouxar.
