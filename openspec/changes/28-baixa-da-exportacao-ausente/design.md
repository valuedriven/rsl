## Context

Hoje quem decide se uma cópia de execução é conferida com o Zotero é o comando, pela flag
`Busca(conferir=…)`. Os comandos com `--rebaixar` conferem; `projeto avaliar` calcula
indicadores sobre as cópias sem conferir. Mesmo nos que conferem, a `Leitura` calcula o elo
"exportação ausente" ao ser construída, e `Leitura.registros` passa a `_coleta` só as cópias
que estão no disco. Por isso `confere_execucoes`, que sabe baixar a ausente, nunca a recebe.
Comandos que nem leem o conteúdo da exportação (`corpus contar`, `deduplicar`, `complementar`,
`projeto mostrar`) também relatam a ausente. Foi observado em 2026-12-15, com `tmp/execucoes/`
inexistente: `indicadores medir --recuperacao` relatou cada exportação como ausente e saiu
DADOS, sem nenhum pedido ao Zotero.

## Goals / Non-Goals

**Goals:** um só ponto lê toda cópia de execução, igual em todos os scripts. O primeiro passo
é sempre perguntar ao Zotero se há versão mais atual. Sem resposta, a presente é usada não
verificada e a ausente vira defasagem. Depois da primeira falha, nenhum pedido novo. Com
`--copia`, nenhum acesso à rede. Só quem lê a exportação acusa a ausência. O comando corretor
sai com os valores reais.

**Non-Goals:** as sementes (instantâneo e leitura viva) e a lista de comandos com `--rebaixar`.

## Decisions

1. **O ponto único fica na leitura do conteúdo, não no comando.** `_coleta` (em
   `busca/registro.py`) é o único chamador de produção de `registros_da_consulta`. Antes de
   ler cada consulta, ela passa a chamar uma função de `busca/copias.py` que torna a cópia
   disponível:
   - com `--copia`, lê sem rede;
   - com `--rebaixar`, baixa sem conferir;
   - nos demais casos, confere pelo `confere_copia`, que é o primeiro passo: o pedido
     condicional da biblioteca e, se preciso, o mapa da coleção.

   A presente igual é reaproveitada; a ausente ou desatualizada é baixada por
   `baixa_execucao`. A flag `Busca.conferir` sai: o comando não escolhe mais. `force` continua
   sendo `--rebaixar`. Alternativa descartada: conferir ao construir a `Leitura`. Ela obrigaria
   `corpus contar`, `projeto mostrar` e a deduplicação, que não leem a cópia, a acessar o
   Zotero, contra as specs de `--copia`, do panorama e da deduplicação.
2. **Garantia por construção.** O autoteste de "Acesso único aos caches" (`autoteste/cache.py`)
   ganha a varredura que reprova, nomeando arquivo e linha, toda leitura de cópia de execução
   fora do ponto único. O caso demonstra que falha com uma leitura direta plantada.
3. **O elo "exportação ausente" nasce na leitura.** `elos_das_execucoes` deixa de calcular a
   ausência ao construir a `Leitura`; continua só com o texto contra o vigente. O ponto único
   acrescenta às defasagens da `Leitura` a exportação que precisava ler e não obteve, com o
   motivo (Zotero sem resposta, ou `--copia`) e o comando corretor, e a relata no momento da
   leitura. Quem não lê não acusa. O "não medido" e a marca `defasado` dos indicadores
   (`defasagens_da_leitura`, `indicadores.py`) passam a consultar as defasagens depois da
   leitura.
4. **Falta de resposta guardada no contexto.** A primeira `FonteExterna` do ponto único fica no
   `Contexto`, ao lado de `_copias_conferidas`, com o motivo. Depois disso, nesta execução do
   comando, nenhum pedido ao Zotero por cópia de execução: a presente segue não verificada e a
   ausente vira defasagem, em qualquer valor de `usar_cache`. É a parada sem nova tentativa do
   `AGENTS.md` §9, valendo também entre as várias `Leitura` de um comando. `DadosInvalidos` da
   baixa (contagem divergente, item movido ausente) continua DADOS.
5. **Comando corretor concreto.** `OBTER_DO_ZOTERO` vira função da consulta e monta
   `python3 -m rsl buscas obter --base <sigla> --expressao <EB> --execucao <id>`.

## Risks / Trade-offs

- `projeto avaliar` e os demais leitores passam a fazer pedidos ao Zotero: um pedido
  condicional por cópia, e o download quando ela mudou ou falta. Aceito: é o primeiro passo que
  o pesquisador pediu. Os pedidos são sequenciais e param na primeira falha.
- A primeira execução depois de apagar `tmp/` baixa todas as coleções lidas, uma a uma, como
  faria `buscas obter`.
- No autoteste, o Zotero é o cliente em memória do contexto hermético. Os casos que liam
  cópias sintéticas sem conferir passam a conferi-las contra ele e podem precisar das coleções
  das execuções sintéticas no simulador.
