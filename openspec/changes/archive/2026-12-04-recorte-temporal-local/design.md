# Design

## Context

- O recorte do protocolo chega a `Busca` como `ano_min`/`ano_max`
  (`busca/__init__.py`), e o critério que o declara é o da dimensão
  `[conferencia] dimensao_recorte` (`leitura.recorte`).
- `registro.aplica_recorte(b, regs)` só roda em `busca derivar` (`derivacao.py`), depois de
  `coleta`, e trata o registro fora do intervalo como divergência (o filtro deveria tê-lo
  impedido): retira, relata e pede investigação.
- Todas as leituras de exportação passam por dois pontos: `registro.coleta(consultas)`
  (derivação, aderência, conjunto derivado da fidelidade, indicadores) e
  `sensibilidade.registros_da_expressao(base, ident, validas)` (execução direta da
  fidelidade, sensibilidade, simulação, anatomia, indicadores). Nenhum dos dois recebe `b`.
- `DESTINOS` e `DESTINO_TEXTO` estão em `gramatica.py`; a leitura da fonte confere o destino
  em `fonte.py`.

## Goals / Non-Goals

**Goals**: recorte local declarado na fonte e aplicado por construção em todo leitor das
exportações da base que o declara; relato separado na derivação.

**Non-Goals**: recorte local de outro critério; mudar a conferência das bases com filtro;
mudar o retorno declarado na importação nem o recorte das bases que aplicam filtro.

## Decisions

**D1. Destino `local` na gramática.** `DESTINOS` ganha `local`, com o texto
"**Localmente**, pelo ano do registro exportado". A leitura da fonte reprova `local` em
critério cujos `ids` não sejam do critério de dimensão `dimensao_recorte` do protocolo
(o `locais["recorte"]` / os CE dessa dimensão), nomeando o critério.

**D2. Bases com recorte local, calculadas uma vez.** `Busca` ganha `bases_recorte_local`
(conjunto de siglas), lido das fontes das bases na primeira consulta e guardado. Base cuja
fonte não se lê não entra (a leitura dela já falha no comando que a usa).

**D3. Recorte nos dois leitores.** Nova função `registro.recorta_local(b, sigla, regs)`:
devolve `(mantidos, retirados)`, com `ano_de` e a mesma janela de `aplica_recorte`; registro
sem ano é mantido. `coleta` e `registros_da_expressao` ganham o parâmetro `b` (palavra-chave,
obrigatório) e aplicam `recorta_local` por consulta quando a base da consulta está em
`bases_recorte_local`. A contagem de conferência de `coleta` (`registros_lidos` contra o
arquivo) continua sobre o arquivo inteiro, antes do recorte. Alternativa descartada: recortar
em cada consumidor — sete pontos para esquecer um.

**D4. Fidelidade com ARQUIVO.** O arquivo dado também passa por `recorta_local` quando a base
é de recorte local: a execução direta e o derivado têm de estar na mesma janela.

**D5. Relato na derivação.** `coleta` guarda nos retirados a marca `recorte = "local"`;
`busca derivar` imprime, por base, "retirados pelo recorte local", e `aplica_recorte` segue
como conferência sobre o que restou (zero esperado). As contagens da busca registram o bruto
da base, os retirados localmente e os que seguem.

**D6. Fonte da ERIC.** `estrategia.toml`: CE1/CE2 com `destino = "local"` e `como` dizendo
que se executa sem filtro de data; a prosa de execução (`como_executar`) troca o passo do
filtro de data pelo de não aplicá-lo e anotar o retorno sem filtro; regenerar.

**D7. Execução sem filtro na importação.** A ERIC passa a executar sem filtro nenhum, e o
registro do PRISMA-S não se preenche com filtro inventado. `busca importar` ganha
`--sem-filtro`, exclusiva de `--filtro`: sem nenhuma das duas, USO; com a primeira, a entrada
grava `filtros` vazio. O manifesto usa `sem_filtro = true` na entrada, e `dados conferir`
aceita `filtros` vazio. A trava contra filtro esquecido fica na importação — a única via que
grava o registro —, não na conferência do arquivo, que não distingue a execução sem filtro da
entrada editada à mão.

## Risks / Trade-offs

- **Volume de exportação**: sem filtro, a EB5 da ERIC cresce (a 5a sem filtro devolveu 1.515
  na SD26), em lotes de 200 (SD15). Custo de sessão, não de método.
- **Ano do registro ≠ ano de publicação**: o recorte usa o ano exportado (`PY`/`Y1` no RIS),
  o mesmo da conferência atual. Registro sem ano fica para a 1ª filtragem.
- **Guarda da defasagem** (change arquivada `conferencias-recusam-execucao-defasada`): o
  recorte entra depois da guarda, que continua antes de qualquer leitura.
