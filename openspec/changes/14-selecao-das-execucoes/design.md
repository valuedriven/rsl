# Design

## Context

Depois da change 13, o registro é lido por `b.registro`. Hoje a vigência segue três regras e a
seleção está repetida em cada análise:

| Comando (módulo) | Carrega | Vigência hoje | Seleção e coleta |
| --- | --- | --- | --- |
| `indicadores diagnosticar --recuperacao` (`anatomia.py` ~55, ~410) | `carrega_consultas` ×2 | pula o nível (`motivo_sem_leitura` ~125) | `registros_da_expressao`, `execucoes_da_expressao` |
| `indicadores gerar` / `medir --recuperacao` (`indicadores.py` ~671, `recuperacao.py` ~57) | `carrega_consultas` | marca `defasado` (relatório); ignora (recuperação) | `coleta`, `mais_recentes`, `identifica` |
| `indicadores medir --sensibilidade` (`sensibilidade.py` ~567) | `carrega_consultas` | reprova a base e segue (~590) | `registros_da_expressao` (definida aqui, ~543) |
| `indicadores medir --fidelidade` (`fidelidade.py` ~42, ~116) | `carrega_consultas` ×2 | reprova (~117) | `consultas_do_corpus`/`selecao_do_corpus`, `coleta`, `identifica`, `recorta_local` |
| `indicadores diagnosticar/simular --sensibilidade` (`simulacao.py` ~68, ~367) | `carrega_consultas` ×2 | reprova (~368) | `registros_da_expressao` |
| `corpus derivar`, `corpus filtrar` (`derivacao.py` ~197) | `consultas_do_corpus` | ignora | `coleta`, `identifica`, `aplica_recorte` |
| `corpus deduplicar`, `complementar`, `contar` (`deduplicacao.py`, `complemento.py`, `auditoria_corpus/contagem.py`) | `b.registro` | ignora | próprias |
| dossiê e panorama (`avaliacao/registro.py` ~157–241, ~334) | `calcula`, `defasadas` | marca `defasado` | — |

A regra passa a ser uma só (decisão do pesquisador, 2026-12-12): **nenhum comando interrompe
por defasagem**. Todo comando que consome execuções lê o cache local, prossegue com as últimas
informações disponíveis e registra no relato cada elo defasado — STR fora do quadro,
procedimento fora da geração, execução fora do texto vigente —, saindo com OK.

Já existem os três elos da conferência da cadeia:
- `problemas_defasagem` (~449, em `busca/execucao.py`) confere as STRs contra o quadro
  (`geracao.problemas_str`) e o procedimento contra a geração
  (`adaptadores.problemas_igualdade`). Hoje só a importação usa essa conferência;
- `busca/indicadores.defasagens` (~89) confere o texto de cada execução contra o vigente;
- o texto vigente é calculado da composição da base (`_textos_vigentes` ~68), a partir das
  STRs gravadas.

A análise hoje não confere o primeiro elo; sem ele, um quadro editado sem as STRs regeneradas
deixa as execuções "vigentes" contra a STR antiga. A `Leitura` reúne os três elos e os
registra.

## Goals / Non-Goals

**Goals:**
- a regra da proposta: defasagem registrada, nunca interrupção;
- uma só leitura das execuções, no registro, que seleciona as últimas informações disponíveis
  e aplica a regra;
- a garantia de que um comando novo que consome execuções não escapa do relato da defasagem.

**Non-Goals:**
- interromper o processamento por defasagem — nenhum elo reprova;
- marcar ou guardar estado de obsolescência em arquivo;
- baixar execuções do Zotero dentro do fluxo (a baixa é passo explícito do pesquisador);
- disparar regeneração automática ou manual parametrizada das etapas defasadas (change
  seguinte);
- tocar a triagem e a extração;
- mudar o panorama e o dossiê além da troca da carga.

## Decisions

**D1. Obsolescência calculada, não registrada.** O efeito cascata vem do cálculo, a cada
leitura: quadro → STR gerada → composição → texto vigente → execução. *Alternativa
descartada:* gravar uma marca "obsoleto" nas etapas posteriores quando o quadro muda. Essa
marca é estado que diverge da fonte (`AGENTS.md` §7 e §8: garantia por construção, número
calculado), exige um gatilho em todo gravador do quadro e não desfaz a marca quando a mudança
é revertida. O cálculo cobre também o caso em que a mudança não altera a STR (termo
subsumido), que não registra defasagem.

**D2. Interface.** `b.registro.leitura(sigla, expressao)` e `b.registro.corpus()` devolvem uma
`Leitura` com:
- `execucoes` — as últimas informações disponíveis da expressão (a mais recente válida, ou
  vazia quando não há leitura);
- `fora` (lista de `(consulta, motivo)`);
- `defasagens` — os três elos (STR, procedimento, execução), cada um com motivo e comando
  corretor;
- `registros()`;
- `identificados(saida)` e o relato das `defasagens` por onde a saída vai.

A conferência dos três elos fica dentro da `Leitura`. Ela reúne `problemas_defasagem`, que sai
de `execucao.py` para o registro, e `defasagens`. A `Leitura` **nunca levanta** por defasagem:
preenche `defasagens` e devolve a seleção com o que há. Ausência de exportação no cache local
também é defasagem registrada (a baixa é passo explícito do pesquisador), nunca DADOS.

Não existe modo que interrompa por defasagem.

**D3. Garantia por construção para comando novo.** O único caminho para os registros de uma
execução passa a ser a `Leitura`. `coleta`, `identifica`, `registros_da_expressao`,
`mais_recentes`, `selecao_do_corpus` e `carrega_consultas` deixam de ser interface do
registro e ficam internos a ele, e todo comando que consome execuções relata as `defasagens`
da sua leitura. Um caso de autoteste varre `src/rsl` e exige que os internos só se importem de
`busca/registro.py`, e os casos por comando provam o relato e falham quando ele é retirado da
`Leitura`.

**D4. Alcance.** Nenhum elo interrompe: a STR defasada, o procedimento defasado e a execução
defasada são registrados por base, e os comandos prosseguem — por base e na união — com as
últimas informações disponíveis. O comando que processa base por base registra a defasagem de
cada base e sai com OK.

**D5. Ordem.** A `Leitura` é construída antes de qualquer acesso externo e antes de qualquer
gravação. Na deduplicação e no complemento, isso quer dizer no início de `cmd_*`, também no
ensaio sem `--gravar`.

## Risks / Trade-offs

- [Muitos casos do autoteste montam execuções sintéticas cujo texto talvez não seja o vigente
  (`indicadores`, `busca`, `corpus`).] → No bloco 1, medir quantos casos tocam a regra.
  Corrigir os fixtures para registrar o texto vigente da composição, e nunca afrouxar o relato
  da defasagem para um caso passar.
- [A conferência do procedimento (`problemas_igualdade`) gera o procedimento de cada base a
  cada comando.] → Ela já roda na importação. O `memo` do contexto guarda a geração. Medir com
  `--tempo` no bloco 1 e no fim.
- [A anatomia deixa de pular o nível defasado.] → Passa a processá-lo com o que há e a
  registrar a defasagem do nível. A mensagem nomeia o nível e a execução.
- [Resultado calculado sobre dado defasado pode ser lido como corrente.] → O relato registra
  cada elo defasado com nome e motivo; `indicadores gerar` mantém a marca `defasado`. O
  panorama e o dossiê relatam o estado sem recusar.
- [O projeto real está hoje com execuções defasadas e sem exportação no cache local.] →
  Nenhum comando reprova por isso: prossegue com as últimas informações e registra a
  defasagem. A reexecução e a baixa são passo do pesquisador; a regeneração automática ou
  manual (parametrizada) fica para change seguinte.
