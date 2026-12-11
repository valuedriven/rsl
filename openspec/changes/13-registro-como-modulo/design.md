# Design

## Context

O registro das execuções está guardado num `execucoes.toml` por base. `busca/registro.py`:
- lê os arquivos pelo `Contexto` (`arquivos_das_bases` ~255);
- agrega a leitura no dict legado (`agrega_registro` ~275, `le_registro` ~309);
- grava por base (`grava_registro` ~328, `grava_toml` ~705).

A interface real é o dict. Quem o indexa direto:

| Módulo | O que faz no dict |
| --- | --- |
| `busca/execucao.py` | `_registro_ou_novo` (~64), `_entrada_do_registro` (~88), alocação de `EXn` em `importa_preparada` (~575), estado no expurgo (~250) e no versionamento (~433), `registrada` (~526) |
| `busca/deduplicacao.py` | `_execucao` (~133), duplicatas e `duplicatas_removidas` (~160), `_grava_registro` privado importado |
| `busca/complemento.py`, `busca/recuperacao.py`, `auditoria_corpus/contagem.py` | `le_registro` e `consultas_todas` |
| `avaliacao/estado.py` (~123), `avaliacao/etapa.py` (~75), `dados.py` (~30, ~205, ~239, ~259, ~384) | `arquivos_das_bases` e `agrega_registro`, em leitura tolerante a erro |

## Goals / Non-Goals

**Goals:**
- um módulo `Registro` cuja interface não expõe o dict;
- todas as gravações do `execucoes.toml` passando por ele;
- a seleção das bases a gravar dentro dele.

**Non-Goals:**
- mudar o formato do arquivo;
- mudar `problemas_registro` (conferência do esquema), que continua recebendo os arquivos lidos;
- mudar as consultas derivadas (`consultas_todas`, `versao_ativa`), que continuam iguais e
  passam a ler do `Registro`.

## Decisions

**D1. Onde mora.** A classe `Registro` fica em `busca/registro.py`. A `Busca` a expõe em
`b.registro`, lida uma vez por `Busca`. Para os leitores tolerantes (conferência e avaliação),
`Registro.le(ctx, bases)` devolve `(registro, erros)` sem levantar exceção. *Alternativa:* um
módulo novo `busca/execucoes.py`. Foi descartada porque mudaria o nome sem acrescentar
locality: o arquivo atual já é o dono do registro (change 07).

**D2. Interface.**

| Grupo | Operações |
| --- | --- |
| Leitura | `existe`, `consultas()` (a lista que `consultas_todas` dá hoje), `entrada(sigla, id)`, `por_identificador(sigla, identificador)` |
| Mudança | `registra(sigla, campos)` (aloca `EXn` e devolve a entrada), `marca(sigla, id, estado)`, `acrescenta_duplicata(sigla, id, item, mantido)` (atualiza `duplicatas_removidas`), `recalcula(sigla, expressao)` (o atual `recalcula_par`) |
| Gravação | `salva()` |

As operações de mudança marcam a base como alterada. `salva()` grava só as bases alteradas, por
`ctx.grava(("fonte", sigla, "execucoes"), texto)`, com a troca por bloco de hoje. Isso
substitui `bases_a_gravar` e o parâmetro `sigla` de `grava_registro`.

**D3. Ordem das gravações.** O expurgo e a deduplicação hoje gravam a cada movimento, para que
uma falha no meio deixe o registro coerente com o Zotero. Eles mantêm essa ordem e chamam
`salva()` a cada movimento. A change 12 garante que a segunda gravação na mesma execução não é
recusada.

**D4. Erros.** As mensagens de hoje (`DadosInvalidos` com o caminho relativo, "nenhum
execucoes.toml nas pastas das bases…") passam para dentro do `Registro`, com o mesmo texto. O
autoteste que compara mensagens não deve mudar.

**D5. Testes.** O autoteste do registro deixa de montar pastas temporárias (`_registro_nas_pastas`,
`_cenario_de_registro`, `_registro_do_projeto` em `autoteste/busca.py` ~2855–2890) e de
substituir `R.grava_toml` e `R.bases_a_gravar` (~4273–4323). Os casos passam a usar um contexto
com `com_fontes` e `com_destino_em_memoria`, e afirmam sobre `Registro` e sobre o destino. Os
testes de preservação byte a byte da troca por bloco continuam sobre texto, sem disco.

## Risks / Trade-offs

- [Muitos chamadores mudam ao mesmo tempo.] → Os blocos migram por chamador, e o autoteste
  completo roda ao fim de cada um. As funções antigas só saem no último bloco, depois de um
  grep sem uso.
- [O autoteste indexa o dict em muitos pontos (`autoteste/busca.py`, `indicadores.py`,
  `dados.py`, `fontes.py`).] → Os casos que montam registro passam a montá-lo pelo texto TOML
  (`com_fontes`), e não pelo dict. Os que só leem passam a usar `Registro`.
