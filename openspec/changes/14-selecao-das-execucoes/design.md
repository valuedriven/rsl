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

Já existem os três elos da conferência da cadeia:
- `busca/execucao.problemas_defasagem` (~449) confere as STRs contra o quadro (`geracao.problemas_str`) e o procedimento contra a geração (`adaptadores.problemas_igualdade`). Hoje só a importação usa essa conferência;
- `busca/indicadores.defasagens` (~89) confere o texto de cada execução contra o vigente;
- o texto vigente é calculado da composição da base (`_textos_vigentes` ~68), a partir das STRs gravadas.

Falta à análise apenas o primeiro elo. Sem ele, um quadro editado sem as STRs regeneradas
deixa as execuções "vigentes" contra a STR antiga.

## Goals / Non-Goals

**Goals:**
- a regra única da proposta;
- uma só leitura das execuções, que aplica a regra;
- a garantia de que um comando novo que consome execuções não escapa da regra.

**Non-Goals:**
- marcar ou guardar estado de obsolescência em arquivo;
- tocar a triagem e a extração;
- mudar o panorama e o dossiê além da troca da carga.

## Decisions

**D1. Obsolescência calculada, não registrada.** O efeito cascata vem do cálculo, a cada
leitura: quadro → STR gerada → composição → texto vigente → execução. *Alternativa
descartada:* gravar uma marca "obsoleto" nas etapas posteriores quando o quadro muda. Essa
marca é estado que diverge da fonte (`AGENTS.md` §7 e §8: garantia por construção, número
calculado), exige um gatilho em todo gravador do quadro e não desfaz a marca quando a mudança
é revertida. O cálculo cobre também o caso em que a mudança não altera a STR (termo
subsumido), que não deve obsoletar nada.

**D2. Interface.** `b.registro.leitura(sigla, expressao, modo="reprova")` e
`b.registro.corpus(modo="reprova")` devolvem uma `Leitura` com:
- `execucoes`;
- `fora` (lista de `(consulta, motivo)`);
- `defasagens`;
- `registros()`;
- `identificados(saida)`.

A conferência dos três elos fica dentro da `Leitura`. Ela reúne `problemas_defasagem`, que sai
de `execucao.py` para o registro, e `defasagens`. Os modos:
- `reprova`, o padrão, levanta `CadeiaDefasada(Reprovado)` com todos os elos;
- `marca` devolve a leitura com `defasagens` preenchido e não levanta nada. Só `calcula` (o
  relatório) e os leitores de diagnóstico (`avaliacao/`) o usam.

Não existe modo que ignore a defasagem.

**D3. Garantia por construção para comando novo.** O único caminho para os registros de uma
execução passa a ser a `Leitura`. `coleta`, `identifica`, `registros_da_expressao`,
`mais_recentes`, `selecao_do_corpus` e `carrega_consultas` deixam de ser interface do
registro e ficam internos a ele. Um caso de autoteste exige que o modo `marca` só apareça em
`busca/indicadores.py` (`calcula`) e em `avaliacao/`. Esse caso precisa provar que reprova
quando um módulo de `busca/` passa a usar `marca`.

**D4. Alcance.** A STR defasada bloqueia todas as bases. O procedimento ou a execução
defasados bloqueiam só a sua base. Os comandos por base (sensibilidade, simulação, anatomia
com `--base` ausente) capturam `CadeiaDefasada` por base, imprimem a recusa, seguem e saem
com o código mais grave, como a sensibilidade faz hoje. Os comandos da união (`corpus *`,
recuperação da união) deixam a exceção subir.

**D5. Ordem.** A `Leitura` é construída antes de qualquer acesso ao Zotero e antes de qualquer
gravação. Na deduplicação e no complemento, isso quer dizer no início de `cmd_*`, também no
ensaio sem `--gravar`.

## Risks / Trade-offs

- [Muitos casos do autoteste montam execuções sintéticas cujo texto talvez não seja o vigente
  (`indicadores`, `busca`, `corpus`).] → No bloco 1, medir quantos casos reprovam ligando a
  regra. Corrigir os fixtures para registrar o texto vigente da composição, e nunca afrouxar a
  regra para um caso passar.
- [A conferência do procedimento (`problemas_igualdade`) gera o procedimento de cada base a
  cada comando.] → Ela já roda na importação. O `memo` do contexto guarda a geração. Medir com
  `--tempo` no bloco 1 e no fim.
- [A anatomia deixa de pular o nível defasado e passa a recusar a base.] → É a decisão do
  pesquisador. A mensagem nomeia o nível e a execução.
- [O projeto real pode estar hoje com execuções defasadas, e todos os comandos da lista
  passariam a reprovar.] → No bloco 1, rodar `projeto mostrar` no projeto real, que relata a
  cadeia sem recusar, e relatar ao pesquisador quais elos estão defasados antes de seguir. Corrigi-los é passo dele
  (reexecução nas bases).
