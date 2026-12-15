## Context

Nos comandos com `Busca(conferir=True)`, a `Leitura` calcula os elos de execução
(`elos_das_execucoes`) ao ser construída, e `Leitura.registros` passa a `_coleta` só as
consultas com exportação no disco. `confere_execucoes`, chamada dentro de `_coleta`, já sabe
baixar a cópia ausente, mas nunca a recebe. Resultado observado em 2026-12-15, com
`tmp/execucoes/` inexistente: `indicadores medir --recuperacao` relatou como ausente cada exportação
e saiu DADOS ("Nenhum registro lido"), sem nenhum pedido ao Zotero.

## Goals / Non-Goals

**Goals:** obter a exportação ausente antes de calcular os elos e de ler; ausente não obtida é
defasagem, nunca DADOS nem FONTE_EXTERNA; nenhum pedido ao Zotero depois da primeira falta de
resposta; comando corretor concreto.

**Non-Goals:** mudar os comandos sem conferência; mudar a regra da cópia presente sem resposta
do Zotero; mudar o instantâneo das sementes.

## Decisions

1. **Obtenção no ponto único da `Leitura`.** Em `Registro._leitura`, quando `b.conferir`,
   resolver o caminho de cada consulta selecionada e obter as ausentes antes de
   `elos_das_execucoes`. Assim o relato das defasagens já sai sem as obtidas, e todo comando
   com conferência herda o comportamento sem tocar em cada `cmd_*`. Alternativa descartada:
   tirar o filtro de `Leitura.registros` — a obtenção viria depois do relato, que continuaria
   nomeando como ausente o que acabou de ser baixado.
2. **Obtenção reaproveita a baixa existente.** A ausente passa por `confere_copia` (que a dá
   como obsoleta sem pedido) e por `_baixa`/`baixa_execucao`, com marcador e conferência de
   `registros_lidos`. `DadosInvalidos` da baixa (contagem divergente, item movido ausente)
   continua DADOS, como `registro-das-execucoes` exige.
3. **Falta de resposta guardada no contexto.** A primeira `FonteExterna` na obtenção de uma
   ausente é guardada no `Contexto` (como `_copias_conferidas`), com o motivo. Daí em diante,
   nesta execução do comando, nenhuma obtenção de ausente faz pedido: a ausente fica
   defasagem, com o motivo "Zotero sem resposta". A conferência das presentes, com a falta já
   guardada, também não faz pedido: fora do modo cache sai FONTE_EXTERNA com o motivo guardado
   (regra atual); no modo cache, a presente é usada como não verificada (regra atual). Isso
   cumpre a parada sem nova tentativa do `AGENTS.md` §9, inclusive entre várias `Leitura` do
   mesmo comando (uma por base).
4. **Comando corretor concreto.** `OBTER_DO_ZOTERO` vira função da consulta, que monta
   `python3 -m rsl buscas obter --base <sigla> --expressao <EB> --execucao <id>` com os valores
   da execução. Os usos no autoteste passam a conferir o comando montado.

## Risks / Trade-offs

- Um comando de medição pode passar a baixar muitas coleções na primeira execução após apagar
  `tmp/`: pedidos sequenciais, um por execução, sem paralelismo. Aceito: é o que `buscas
  obter` faria, um a um.
- Fora do modo cache, ausentes sem resposta viram defasagem, mas uma presente na mesma
  execução do comando ainda sai FONTE_EXTERNA. Assimetria aceita pelo escopo (regra da
  presente mantida).
