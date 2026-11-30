# Tasks

## 1. Fonte e gramática

- [x] 1.1 Acrescentar `[documentos] avaliacao` ao esquema e ao `config.toml` (verificar com `configuracao mostrar` e com a reprovação de arquivo ausente de `documentos conferir`) e criar `docs/avaliacao.toml` com `versao`, `[faixas]`, `[[componentes]]`, `[[arestas]]`,
  `[[secoes]]` e `[[secoes.criterios]]`, cobrindo os componentes do protocolo e os de código do
  pipeline vigente (engine de derivação e adaptador por base) e as arestas de construção,
  conferência e manuais; verificar que `documentos gramatica` exibe o grupo e que a rubrica
  valida contra o protocolo.
- [x] 1.2 Declarar o esquema de `docs/avaliacao.toml` em `src/rsl/gramatica.py`, com campo,
  tipo e exigência, inclusive `fonte` do componente (`protocolo`, `codigo`, `artefato`) e os
  campos da aresta; verificar que `documentos gramatica` mostra o grupo e que campo ausente ou
  desconhecido termina com PROTOCOLO_ILEGIVEL.
- [x] 1.3 Validar a rubrica e o grafo contra o projeto (componente no vocabulário declarado,
  `check` no registro, peso positivo, faixas ordenadas, grafo acíclico, componente de código
  com módulo existente); verificar que cada defeito injetado reprova com REPROVADO e nomeia o
  elemento.
- [x] 1.4 Acrescentar ao autoteste os casos de esquema e de validação da rubrica; verificar
  que cada caso falha com a verificação desligada e reprova com o código esperado quando
  ligada.
- [x] 1.5 Provar a aresta do engine/adaptador: injetar `STR3` defasada e exigir REPROVADO em
  `documentos conferir`; declarar a aresta `ENG -> PROC` sem verificação que a imponha e
  exigir REPROVADO nomeando a aresta; verificar que `projeto impacto ENG` lista os
  procedimentos.
- [x] 1.6 Cobrir a estrutura do pipeline: verificar que os componentes `FCT`, `CT`, `STR`,
  `ENG`, `ADP` e `PROC` estão no grafo, que a aresta que falta reprova e que o panorama usa o
  mesmo grafo.

## 2. Registro de verificações e dossiê

- [x] 2.1 Criar o registro de verificações que associa id a cada conferência e métrica já
  existente, sem reimplementar cálculo; verificar que todo id da rubrica resolve e que id
  desconhecido reprova.
- [x] 2.2 Implementar `projeto avaliar` na forma simples (índice global, tabela por seção,
  achados prioritários e o que não foi medido); verificar que a saída não grava arquivo e que
  os códigos de saída seguem a tabela do projeto.
- [x] 2.3 Implementar `--detalhado`, com critério, estado, evidência, métricas e impacto na
  cascata por seção; verificar que cada critério exibe a evidência que o sustenta.
- [x] 2.4 Implementar `--json` e `--secao ID`; verificar que o JSON contém seções, critérios,
  métricas e achados e que o filtro restringe a exibição sem alterar o índice.
- [x] 2.5 Implementar índice, cobertura, `sem dado` e `não aplicável`, com a etapa corrente
  impressa; verificar que ausência de execução não eleva o índice e que seção sem critério
  determinado sai como `não avaliada`.
- [x] 2.6 Implementar o bloco de métricas de qualidade (aderência, fidelidade, sensibilidade,
  cobertura de campo e as demais da tabela de índices) com valor, limiar, origem e data;
  verificar que métrica sem medição sai como `não medido` e que métrica sem limiar não entra
  no índice.
- [x] 2.7 Implementar os achados `A01…` com componente, evidência, classe de conserto e
  dependentes; verificar que `data/pendencias.json` permanece inalterado e que a prioridade é
  declarada como proposta.
- [x] 2.8 Acrescentar ao autoteste os casos de índice, cobertura, `sem dado`, achados e
  métricas; verificar que cada caso reprova o defeito injetado.
- [x] 2.9 Registrar as métricas de estado que o panorama lê (aderência, fidelidade,
  sensibilidade com amostra e classificados, cobertura de campo, coerência entre expressões e
  as contagens da busca); verificar que cada uma resolve e que a ausência sai como
  `não medido`.
- [x] 2.10 Implementar a função única de inferência de etapa e próximo passo, usada por
  `avaliar` e `panorama`; verificar que os dois não discordam quando leem os mesmos artefatos.
- [x] 2.11 Marcar como `defasado` a métrica cuja execução registrada não traz o texto vigente
  da expressão, ou não traz texto; o critério reprova com a execução nomeada e o próximo passo
  propõe reexecutar a busca. Verificar com o autoteste que o texto vigente não é marcado, que
  o texto diferente e o ausente são, e que a aderência defasada não propõe remedir.

## 3. Cascata

- [x] 3.1 Implementar `projeto impacto COMPONENTE` com fecho transitivo em ordem topológica,
  tipo de aresta e ação; verificar a cadeia `FCT3 -> CT3 -> STR3 -> ENG -> PROC` e que
  componente desconhecido termina com USO.
- [x] 3.2 Implementar `projeto cascata` mapeando as verificações existentes sobre as arestas;
  verificar que `construcao` reprova a defasagem, `conferencia` sai `sem dado` quando não há
  medição, `manual` é declarada não detectável e componente de código sai como `prova no
  autoteste, não executada`.
- [x] 3.3 Provar a aresta de construção no autoteste: injetar `STR3` defasada e exigir
  REPROVADO; declarar aresta de construção sem verificação que a imponha e exigir REPROVADO
  nomeando a aresta.
- [x] 3.4 Acrescentar ao autoteste os casos de ciclo, componente inexistente, tipo inválido e
  ordem topológica; verificar que cada caso falha com a verificação desligada.
- [x] 3.5 Verificar que `projeto panorama --mapa` deriva do mesmo grafo e que, sem
  `docs/avaliacao.toml`, o mapa mínimo não inventa arestas.

## 4. Panorama e visão geral

- [x] 4.1 Implementar `projeto panorama` na forma padrão: etapa inferida com evidência,
  artefatos presentes e ausentes, execuções, métricas medidas e não medidas, pendências e
  próximo passo; verificar que não grava arquivo e que a saída não depende de outra
  conferência.
- [x] 4.2 Implementar `--mapa`, `--etapas`, `--fluxo` e `--json` como views do mesmo estado;
  verificar que cada view mostra o recorte declarado e que nenhuma recalcula de forma
  divergente.
- [x] 4.3 Implementar a degradação: artefato ausente ou ilegível vira `ausente`/`ilegível`; só
  configuração inválida e protocolo ilegível são fatais; verificar com estado mínimo e com
  exportação ausente.
- [x] 4.4 Implementar a distinção entre pendências dos artefatos e pendências registradas, com
  os `PDnn`; verificar que `data/pendencias.json` permanece inalterado.
- [x] 4.5 Implementar o próximo passo proposto, marcado como sugestão; verificar que etapa
  indeterminada lista alternativas e não escolhe.
- [x] 4.6 Implementar a cobertura estrutural: lista de artefatos derivada das chaves de
  `[documentos]`, `[dados]`, `[analise]` e `[saidas]`, com templates expandidos; verificar que
  chave nova aparece ou reprova.
- [x] 4.7 Acrescentar ao autoteste os casos do panorama: estado mínimo, todos os artefatos,
  cada view, sem escrita, sem rede, sem subprocesso e JSON; verificar que cada caso falha com
  a regra desligada.
- [x] 4.8 Verificar que `panorama` e `avaliar` usam a mesma função de etapa, e que `panorama`
  e `cascata` usam o mesmo grafo e o mesmo registro de verificações, sem resultado divergente.

## 5. Interface, documentação e skills

- [x] 5.1 Registrar `projeto panorama`, `projeto avaliar`, `projeto impacto` e `projeto
  cascata` em `src/rsl/__main__.py`, com a descrição do grupo `projeto` como "visão geral,
  avaliação, cascata, autoteste e pendências"; verificar que a ajuda do grupo `projeto` lista
  os quatro e que a ajuda de cada comando mostra as opções.
- [x] 5.2 Atualizar `README.md`: `projeto panorama` na primeira leitura, o mapa com
  `docs/avaliacao.toml`, a nota de precedência sobre o grafo e a diretriz de visão geral em
  comando único; verificar que o caminho aparece uma vez e que a seção de precedência remete
  ao arquivo.
- [x] 5.3 Atualizar `docs/procedimentos.md`: primeira leitura com `projeto panorama`,
  conferências transversais e passo de `registrar-decisao`; regenerar o bloco do catálogo no
  guia; verificar que `catalogo gerar` sai OK e que nenhum comando novo fica sem citação.
- [x] 5.4 Atualizar a skill `revisar-projeto` para começar pelo panorama, ler o dossiê e
  responder os critérios manuais; verificar que ela cita os comandos e que `catalogo gerar`
  continua OK.
- [x] 5.5 Atualizar a skill `registrar-decisao` para consultar `projeto impacto` antes de
  registrar emenda; verificar a citação e a passagem do catálogo.
- [x] 5.6 Rodar a verificação de integração: `projeto autoteste`, `documentos conferir`,
  `dados conferir`, `catalogo gerar`, `projeto panorama` e `projeto avaliar`; verificar os
  códigos e relatar o que não foi medido.

## 6. Correções da verificação

- [x] 6.1 Reservar o stdout de `--json` ao objeto legível por máquina: a linha que nomeia o
  código de saída vai para o `stderr`; erros de rubrica e de uso também saem em JSON, o
  objeto traz `codigo` e `--secao` restringe também as métricas. Verificar que `avaliar
  --json` e `cascata --json` passam por `json.loads` mesmo com código 1.
- [x] 6.2 Marcar `contagens_busca` como `defasado` quando a execução registrada não traz o
  texto vigente, e avisar no `panorama --fluxo` que as contagens são da execução antiga.
  Verificar que a métrica sai `defasado` e o aviso aparece.
- [x] 6.3 Imprimir, no painel padrão do panorama, que a rubrica não está configurada quando o
  arquivo falta; verificar a linha no texto e no autoteste.
- [x] 6.4 Provar no autoteste que o panorama não grava arquivo (interceptação de abertura em
  escrita e de operações de `os`) e que, com a degradação desligada (`coletar(..., ligada=False)`),
  a ausência interrompe a visão.
- [x] 6.5 Mapear `docs/protocolo_analise.md` em `[documentos] protocolo_analise`, no
  `config.toml`, no `README.md`, no guia e na skill `analisar-conteudo-dos-estudos` (fonte da
  análise de conteúdo, M4/E1); verificar que o panorama o lista, que `configuracao mostrar` o
  exibe e que `documentos conferir` o confere.
- [x] 6.6 Nomear, no achado, a verificação e o comando que a executa, além do componente; um
  achado de métrica defasada propõe reexecutar a busca. Verificar no texto e no JSON.
- [x] 6.7 Cobrir com autoteste os cenários de CLI restantes: `--secao`, `--detalhado`,
  componente desconhecido com USO e configuração inválida com CONFIGURACAO.

## 7. Ajustes da verificação final

- [x] 7.1 `--secao` restringe as métricas também quando a seção não tem critério de medida;
  autoteste com a seção `questao`.
- [x] 7.2 Aresta manual do `cascata` exibe a skill do registro, não o id; a validação recusa
  verificação não manual no lugar da skill.
- [x] 7.3 `projeto impacto` lista todas as arestas do fecho, inclusive caminhos alternativos
  (`ENG -> ADP -> PROC`); autoteste correspondente.
- [x] 7.4 O dossiê reusa as checagens e métricas de `estado.coletar`, sem executar duas vezes
  a mesma verificação.
- [x] 7.5 Documentar que os nomes de `[faixas]` são fixos pelo esquema; atualizar gramática e
  design.
- [x] 7.6 Autoteste cobre rubrica ausente e ausência de escrita em `avaliar`, cascata sem
  defeito, cache de exportação ausente e etapa não representada.

## 8. Ajustes da verificação das views e da rubrica

- [x] 8.1 `--etapas` mostra a evidência de cada etapa, e não só a da etapa inferida; o
  estado carrega `evidencias_etapas`. Verificar com M1 (`docs/plano.md`) e M3/E1.
- [x] 8.2 `--mapa` marca `defasado` o componente cuja aresta de construção reprovou e
  `não medido` o das arestas sem dado; componentes de código continuam como prova no
  autoteste. Verificar com `estrutura_str` reprovada.
- [x] 8.3 O painel padrão do panorama imprime as conferências transversais, declara o
  autoteste não executado nesta chamada e lista as conferências reprovadas no próximo passo.
- [x] 8.4 O autoteste do panorama injeta uma chave nova no esquema, monta o estado mínimo
  (só `config.toml` e protocolo) e confere o conteúdo das views, não só a saída não vazia.
- [x] 8.5 Protocolo ilegível sobe como `DadosInvalidos` (código tipado), sem traceback;
  componente repetido reprova pela lista bruta, e componente de artefato com caminho
  inexistente e aresta manual com skill inexistente reprovam.
- [x] 8.6 Achados automáticos saem com `status: "medido"`; perguntas manuais saem na lista
  própria com `status: "manual"`; o próximo passo de M3/E2 considera pendências abertas; as
  duas listas de pendências declaram a origem.
- [x] 8.7 O componente declara `estado` (`presenca`, `procedimento`, `execucao`, `metricas`)
  na gramática e em `docs/avaliacao.toml`; `_estado_componente` e `_classe` não dependem mais
  dos ids `MET`/`EXEC`/`PROC`.
- [x] 8.8 Rodar `projeto autoteste`, `documentos conferir`, `dados conferir`, `catalogo
  gerar`, `projeto panorama`, `projeto avaliar`, `projeto impacto` e `projeto cascata` no
  estado concluído; verificar os códigos e o que não foi medido. Autoteste: 1199 casos.

## 9. Correções da verificação independente

- [x] 9.1 Provar a aresta `STR -> EB` pela composição das expressões: `_impoe_str_eb`
  consulta `d["expressoes"]`; aresta fora da composição reprova e a aresta genérica
  `STR -> EB` continua aceita. Autoteste com `STR4 -> EB2` (reprova) e `STR4 -> EB3`
  (aceita).
- [x] 9.2 Marcar `MET` como `defasado` no `--mapa` quando qualquer métrica estiver
  defasada; autoteste do componente de métricas.
- [x] 9.3 Cobrir com autoteste cobertura parcial, nenhuma seção avaliada, sensibilidade
  parcial, aresta de conferência sem dado, etapa indeterminada e bloqueio de `socket` e
  `http.client`; atualizar a contagem do autoteste.

## Workflow follow-up

- Arquivar a change depois que as verificações acima passarem e o pesquisador aprovar a
  rubrica inicial e as views do panorama.
