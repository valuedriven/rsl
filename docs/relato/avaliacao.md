# Dossiê de consistência do projeto

Avaliação em 2026-12-17T08:01:43-03:00.

- **rubrica:** versão 1.0 (`[gestao] avaliacao`)
- **etapa inferida:** M3/E2 — Localização dos estudos
  - **evidência:** execucao.buscas (docs/execucao/buscas); execucao.sensibilidade (`[execucao] sensibilidade`); execucao.sensibilidade (`[execucao] sensibilidade`); execucao.sensibilidade (`[execucao] sensibilidade`); execucao.sensibilidade (`[execucao] sensibilidade`)
- o índice mede consistência verificável e estado; não mede qualidade científica

## Índice global

**Índice global:** 82% (bom) — cobertura 55%

## Tabela por seção

| seção | peso | índice | cobertura | diagnóstico |
| --- | --- | --- | --- | --- |
| questao | 2 | 100% | 29% | excelente |
| controle-terminologico | 2 | 100% | 50% | excelente |
| estrutura | 3 | 100% | 100% | excelente |
| busca | 3 | 29% | 50% | insuficiente |
| cascata | 2 | 100% | 60% | excelente |
| relato | 1 | — | 0% | não avaliado |

## Critérios por seção

### questao — Questão, objetivos e escopo

| critério | estado | componente | evidência | métrica | impacto |
| --- | --- | --- | --- | --- | --- |
| Q01 A questão geral e as questões específicas sustentam os objetivos declarados | manual | QGR | pergunta ao revisor — skill `revisar-projeto` | — | — |
| Q02 As questões específicas estão na forma e na numeração exigidas | atendido | QER | verificação automática passou | — | — |
| Q03 O protocolo foi validado com pesquisador expert | manual | QGR | pergunta ao revisor — skill `revisar-projeto` | — | — |

### controle-terminologico — Controle terminológico e vocabulário

| critério | estado | componente | evidência | métrica | impacto |
| --- | --- | --- | --- | --- | --- |
| T01 Quadro, instrumentos, facetas e strings estão coerentes | atendido | QT | verificação automática passou | — | STR, EB, ENG, ADP, PROC, EXEC, MET |
| T02 Cobertura da decisão do ReT sobre os termos do protocolo | medido | QT | 241/241 termos com aceite do ReT ou só com sugestões | valor 1; limiar None; origem arquivo de termos (`[protocolo] termos`); data 2026-12-16T22:03:03 | STR, EB, ENG, ADP, PROC, EXEC, MET |
| T03 A decisão terminológica foi revista e registrada | manual | QT | pergunta ao revisor — skill `estabelecer-controle-terminologico` | — | STR, EB, ENG, ADP, PROC, EXEC, MET |

### estrutura — Estrutura da busca e do pipeline

| critério | estado | componente | evidência | métrica | impacto |
| --- | --- | --- | --- | --- | --- |
| E01 Cada STR é a gerada do quadro terminológico da sua faceta | atendido | STR | verificação automática passou | — | EB, ENG, ADP, PROC, EXEC, MET |
| E02 A composição das expressões é coerente com as strings e as âncoras | atendido | EB | verificação automática passou | — | EXEC, MET |
| E03 O procedimento gravado de cada base é o gerado da fonte | atendido | PROC | verificação automática passou | — | EXEC, MET |
| E04 Facetas, quadro, strings e expressões estão na forma do protocolo | atendido | FCT | verificação automática passou | — | QT, STR, EB, ENG, ADP, PROC, EXEC, MET |

### busca — Execução, recuperação das sementes e sensibilidade

| critério | estado | componente | evidência | métrica | impacto |
| --- | --- | --- | --- | --- | --- |
| B01 Recuperação das sementes acima do limiar | reprovado | MET | defasado — 1/15 sementes recuperadas na união; wos: 1/10 = 10.0%; scopus: 1/8 = 12.5%; eric: 0/5 = 0.0%; brapci: 0/3 = 0.0%; wos EB4 (texto diferente do vigente); scopus EB4 (texto diferente do vigente); eric EB4 (texto diferente do vigente); brapci EB4 (texto diferente do vigente) | valor 0.0667; limiar 0.8; origem protocolo; data 2026-12-04T19:52:00-03:00 | — |
| B02 Divergência do teste de fidelidade dentro do limite | reprovado | MET | defasado — wos divergência simétrica da derivação em wos (EB2): 89.1%; wos divergência simétrica da derivação em wos (EB3): 86.2%; scopus divergência simétrica da derivação em scopus (EB2): 95.3%; scopus divergência simétrica da derivação em scopus (EB3): 92.2%; execução defasada: wos EB2 (texto diferente do vigente); wos EB4 (texto diferente do vigente); wos EB3 (texto diferente do vigente); wos EB4 (texto diferente do vigente); scopus EB2 (texto diferente do vigente); scopus EB4 (texto diferente do vigente); scopus EB3 (texto diferente do vigente); scopus EB4 (texto diferente do vigente) | valor 0.953; limiar 0.1; origem protocolo; data 2026-12-04T19:52:00-03:00 | — |
| B03 Fração elegível da amostra da expressão de controle | sem dado | MET | parcial — a medida vale dentro da expressão de controle: estima a fração elegível da perda EB5 − EB4 e não mede a perda de elegíveis fora de STR1 AND STR2; para a perda total, é no máximo um limite inferior; amostragem sistemática sobre a perda ordenada por título; 0/51 classificados; wos EB4 (texto diferente do vigente); wos EB5 (texto diferente do vigente); wos: 0/0 = — (defasado); scopus: 21/51 = 41.2% (defasado); eric: 0/0 = — (defasado); brapci: 0/0 = — (defasado) | valor —; limiar None; origem protocolo; data 2026-12-04T19:55:00-03:00 | — |
| B04 Cobertura de campo dos blocos de cada base | medido | ADP | wos FCT1: 28/28; wos FCT2: 31/31; wos FCT3: 86/86; wos FCT4: 21/21; scopus FCT1: 28/28; scopus FCT2: 31/31; scopus FCT3: 86/86; scopus FCT4: 21/21; eric FCT1: 8/8; eric FCT2: 8/10; eric FCT3: 29/29; eric FCT4: 7/7; brapci FCT1: 20/20; brapci FCT2: 11/11; brapci FCT3: 30/30; brapci FCT4: 7/7 | valor 0.996; limiar None; origem recálculo da cobertura sobre a fonte de cada base; data — | PROC, EXEC, MET |
| B05 Sintaxe verificada por medição ou fonte nas bases executadas | medido | ADP | wos: 20/24; scopus: 24/25; eric: 21/33; brapci: 11/15 | valor 0.784; limiar None; origem fonte do procedimento de busca (`[[sintaxe]]`); data — | PROC, EXEC, MET |
| B06 Registro das execuções e sondagens coerente com o protocolo | atendido | EXEC | verificação automática passou | — | MET |
| B07 Os resultados da busca foram avaliados quanto à pertinência | manual | EXEC | pergunta ao revisor — skill `avaliar-busca` | — | MET |
| B08 Calibração da executada pela interseção das quatro facetas (descritiva) | medido | MET | defasado — wos: 25/183 = 13.7%; scopus: 47/281 = 16.7%; eric: 4/48 = 8.3%; brapci: 1/10 = 10.0% | valor 0.0833; limiar None; origem casamento local sobre a exportação da executada; descritiva, sem limiar; data 2026-12-04T19:52:00-03:00 | — |

### cascata — Cascata e garantia das arestas

| critério | estado | componente | evidência | métrica | impacto |
| --- | --- | --- | --- | --- | --- |
| C01 A aresta QT → STR é imposta pela verificação da STR | atendido | STR | verificação automática passou | — | EB, ENG, ADP, PROC, EXEC, MET |
| C02 A aresta ADP → PROC é imposta pela igualdade com a geração | atendido | PROC | verificação automática passou | — | EXEC, MET |
| C03 O engine é provado pelo autoteste do engine | sem dado | ENG | prova no autoteste, não executada nesta chamada; rode `projeto validar --autoteste` | — | ADP, PROC, EXEC, MET |
| C04 As emendas que atingem o grafo declaram o impacto na mensagem do commit | manual | PROC | pergunta ao revisor — skill `registrar-decisao` | — | EXEC, MET |

### relato — Relato e decisão

| critério | estado | componente | evidência | métrica | impacto |
| --- | --- | --- | --- | --- | --- |
| R01 O relatório responde à lista do PRISMA e declara as adaptações | não aplicável | MET | etapa M4/E2 ainda não alcançada | — | — |
| R02 Os achados abertos foram tratados ou encerrados | não aplicável | PROC | etapa M4/E2 ainda não alcançada | — | EXEC, MET |

## Métricas de qualidade

| id | estado | valor | limiar | origem | data | detalhe | faixa de decisão |
| --- | --- | --- | --- | --- | --- | --- | --- |
| recuperacao_sementes | defasado | 0.0667 | 0.8 | protocolo | 2026-12-04T19:52:00-03:00 | 1/15 sementes recuperadas na união; wos: 1/10 = 10.0%; scopus: 1/8 = 12.5%; eric: 0/5 = 0.0%; brapci: 0/3 = 0.0%; wos EB4 (texto diferente do vigente); scopus EB4 (texto diferente do vigente); eric EB4 (texto diferente do vigente); brapci EB4 (texto diferente do vigente) | — |
| fidelidade | defasado | 0.953 | 0.1 | protocolo | 2026-12-04T19:52:00-03:00 | wos divergência simétrica da derivação em wos (EB2): 89.1%; wos divergência simétrica da derivação em wos (EB3): 86.2%; scopus divergência simétrica da derivação em scopus (EB2): 95.3%; scopus divergência simétrica da derivação em scopus (EB3): 92.2%; execução defasada: wos EB2 (texto diferente do vigente); wos EB4 (texto diferente do vigente); wos EB3 (texto diferente do vigente); wos EB4 (texto diferente do vigente); scopus EB2 (texto diferente do vigente); scopus EB4 (texto diferente do vigente); scopus EB3 (texto diferente do vigente); scopus EB4 (texto diferente do vigente) | — |
| sensibilidade | parcial | — | — | protocolo | 2026-12-04T19:55:00-03:00 | a medida vale dentro da expressão de controle: estima a fração elegível da perda EB5 − EB4 e não mede a perda de elegíveis fora de STR1 AND STR2; para a perda total, é no máximo um limite inferior; amostragem sistemática sobre a perda ordenada por título; 0/51 classificados; wos EB4 (texto diferente do vigente); wos EB5 (texto diferente do vigente); wos: 0/0 = — (defasado); scopus: 21/51 = 41.2% (defasado); eric: 0/0 = — (defasado); brapci: 0/0 = — (defasado) | (0.05, 0.15) |
| calibracao | defasado | 0.0833 | — | casamento local sobre a exportação da executada; descritiva, sem limiar | 2026-12-04T19:52:00-03:00 | wos: 25/183 = 13.7%; scopus: 47/281 = 16.7%; eric: 4/48 = 8.3%; brapci: 1/10 = 10.0% | — |
| cobertura_campo | medido | 0.996 | — | recálculo da cobertura sobre a fonte de cada base | — | wos FCT1: 28/28; wos FCT2: 31/31; wos FCT3: 86/86; wos FCT4: 21/21; scopus FCT1: 28/28; scopus FCT2: 31/31; scopus FCT3: 86/86; scopus FCT4: 21/21; eric FCT1: 8/8; eric FCT2: 8/10; eric FCT3: 29/29; eric FCT4: 7/7; brapci FCT1: 20/20; brapci FCT2: 11/11; brapci FCT3: 30/30; brapci FCT4: 7/7 | — |
| controle_terminologico | medido | 1 | — | arquivo de termos (`[protocolo] termos`) | 2026-12-16T22:03:03 | 241/241 termos com aceite do ReT ou só com sugestões | — |
| sintaxe_medida | medido | 0.784 | — | fonte do procedimento de busca (`[[sintaxe]]`) | — | wos: 20/24; scopus: 24/25; eric: 21/33; brapci: 11/15 | — |
| coerencia_expressoes_estado | medido | 1 | — | protocolo (composição das expressões) | — | coerente | — |
| contagens_busca | defasado | {'wos': {'execucoes': 1, 'identificados': 183, 'duplicatas': 0, 'unicos': 183}, 'scopus': {'execucoes': 1, 'identificados': 281, 'duplicatas': 0, 'unicos': 281}, 'eric': {'execucoes': 4, 'identificados': 84, 'duplicatas': 16, 'unicos': 68}, 'brapci': {'execucoes': 1, 'identificados': 10, 'duplicatas': 0, 'unicos': 10}} | — | registro das execuções (o `execucoes.toml` de cada pasta de base) | 2026-12-16T22:03:03 | wos: 183 identificados, 183 únicos; scopus: 281 identificados, 281 únicos; eric: 84 identificados, 68 únicos; brapci: 10 identificados, 10 únicos; execução defasada: wos EB4 (texto diferente do vigente); scopus EB4 (texto diferente do vigente); eric EB4 (texto diferente do vigente); brapci EB4 (texto diferente do vigente) | — |

## Achados propostos

A prioridade é sugestão; o tratamento do achado é decisão do pesquisador.

| id | componente | evidência | verificação | comando | classe | dependentes |
| --- | --- | --- | --- | --- | --- | --- |
| A01 | MET | defasado — 1/15 sementes recuperadas na união; wos: 1/10 = 10.0%; scopus: 1/8 = 12.5%; eric: 0/5 = 0.0%; brapci: 0/3 = 0.0%; wos EB4 (texto diferente do vigente); scopus EB4 (texto diferente do vigente); eric EB4 (texto diferente do vigente); brapci EB4 (texto diferente do vigente) | recuperacao_sementes | indicadores medir | reexecutar a busca e remedir | — |
| A02 | MET | defasado — wos divergência simétrica da derivação em wos (EB2): 89.1%; wos divergência simétrica da derivação em wos (EB3): 86.2%; scopus divergência simétrica da derivação em scopus (EB2): 95.3%; scopus divergência simétrica da derivação em scopus (EB3): 92.2%; execução defasada: wos EB2 (texto diferente do vigente); wos EB4 (texto diferente do vigente); wos EB3 (texto diferente do vigente); wos EB4 (texto diferente do vigente); scopus EB2 (texto diferente do vigente); scopus EB4 (texto diferente do vigente); scopus EB3 (texto diferente do vigente); scopus EB4 (texto diferente do vigente) | fidelidade | indicadores medir | reexecutar a busca e remedir | — |

## Conferências de infraestrutura reprovadas

Sem peso; não entram no índice nem na cobertura.

—

## Não medido

Sem dado; não conta como aprovado:

- busca/B03 MET: parcial — a medida vale dentro da expressão de controle: estima a fração elegível da perda EB5 − EB4 e não mede a perda de elegíveis fora de STR1 AND STR2; para a perda total, é no máximo um limite inferior; amostragem sistemática sobre a perda ordenada por título; 0/51 classificados; wos EB4 (texto diferente do vigente); wos EB5 (texto diferente do vigente); wos: 0/0 = — (defasado); scopus: 21/51 = 41.2% (defasado); eric: 0/0 = — (defasado); brapci: 0/0 = — (defasado)
- cascata/C03 ENG: prova no autoteste, não executada nesta chamada; rode `projeto validar --autoteste`

## Não aplicável

Etapa ainda não alcançada:

- relato/R01: etapa M4/E2 ainda não alcançada
- relato/R02: etapa M4/E2 ainda não alcançada

## Achados manuais / perguntas ao revisor

Status manual; não entram no índice:

- questao/Q01 QGR: pergunta ao revisor — skill `revisar-projeto`
- questao/Q03 QGR: pergunta ao revisor — skill `revisar-projeto`
- controle-terminologico/T03 QT: pergunta ao revisor — skill `estabelecer-controle-terminologico`
- busca/B07 EXEC: pergunta ao revisor — skill `avaliar-busca`
- cascata/C04 PROC: pergunta ao revisor — skill `registrar-decisao`
